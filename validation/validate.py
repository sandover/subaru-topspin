"""Check the two original reported trails in the saved HSC images."""

import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import tarfile
import warnings

import numpy as np
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from scipy.optimize import minimize
from scipy.signal import fftconvolve

HERE = Path(__file__).resolve().parent
NIGHTS = ((18, 3, (23680, 23710, 23722)), (20, 4, (24324, 24336, 24352)))
HELD = 24344
SCALE = 0.168
TARGET = Path(__file__).resolve().parents[1]
warnings.filterwarnings("ignore", message="All-NaN slice encountered")
sys.path.insert(0, str(TARGET))
from predict import ARCSEC, info, ray


def read(archive, index, day, target):
    data = {}
    refs = []
    grid = None
    for member in archive.getmembers():
        if not member.isfile() or not member.name.split("/")[1].startswith(
            f"{index}-warps"
        ):
            continue
        visit = int(Path(member.name).stem.split("-")[-1])
        blob = archive.extractfile(member).read()
        with fits.open(io.BytesIO(blob), memmap=False) as hdus:
            header = hdus[0].header
            wcs = WCS(hdus[1].header)
            grid = grid or wcs
            assert grid.wcs.compare(wcs.wcs), member.name
            stamp = Time(header["DATE-AVG"], scale=header["TIMESYS"].lower()).utc
            bad = sum(
                1 << bit
                for name, bit in hdus[2].header.items()
                if name.startswith("MP_")
                and name not in ("MP_DETECTED", "MP_DETECTED_NEGATIVE")
            )
            valid = (hdus[2].data & bad) == 0
            valid &= np.isfinite(hdus[3].data) & (hdus[3].data > 0)
            image = np.where(valid, hdus[1].data.astype(float), np.nan)
            if visit in target:
                assert stamp.isot[:10] == f"2015-03-{day:02}"
                data[visit] = (
                    image,
                    wcs,
                    stamp,
                    header["EXPTIME"],
                    hashlib.sha256(blob).hexdigest(),
                )
            elif stamp.isot[:10] != f"2015-03-{day:02}" and header["EXPTIME"] >= 100:
                refs.append(image)
    ref = np.nanmedian(refs, axis=0)
    ref[np.isfinite(refs).sum(axis=0) < 5] = np.nan
    return data, ref, len(refs)


def filter_image(image, sigma, travel):
    # The broad annulus removes a local pedestal from the PSF fit.
    y, x = np.mgrid[-10:11, -10:11]
    profile = sum(
        np.exp(
            -((x - step * travel[0]) ** 2 + (y - step * travel[1]) ** 2)
            / (2 * sigma**2)
        )
        for step in (np.arange(11) + 0.5) / 11 - 0.5
    )
    profile /= profile.sum()
    annulus = ((x * x + y * y >= 36) & (x * x + y * y <= 100)).astype(float)
    valid = np.isfinite(image).astype(float)
    image = np.nan_to_num(image)
    area = fftconvolve(valid, annulus, mode="same")
    pedestal = fftconvolve(image, annulus, mode="same") / np.maximum(area, 1)
    response = fftconvolve(valid, profile**2, mode="same")
    throughput = fftconvolve(valid, profile, mode="same")
    numerator = fftconvolve(image, profile, mode="same") - pedestal * throughput
    good = (throughput >= 0.98) & (area >= annulus.sum() * 0.75)
    flux = np.divide(numerator, response, out=np.full_like(image, np.nan), where=good)
    flux -= np.nanmedian(flux)
    noise = 1.4826 * np.nanmedian(abs(flux))
    return flux, noise


def sample(image, positions):
    return map_coordinates(
        image, positions[..., ::-1].reshape(-1, 2).T, order=1, cval=np.nan
    ).reshape(positions.shape[:-1])


def combined(maps, centers, scales, offsets, delta):
    vals = np.array(
        [sample(m, pos + delta + offsets * t) for m, (pos, t) in zip(maps, centers)]
    )
    return np.einsum("i,i...->...", 1 / scales**2, vals) / np.linalg.norm(1 / scales)


def fit_track(maps, centers, scales, fixed_offsets=None):
    def cost(params):
        delta, velocity = params[:2], params[2:]
        values = combined(
            maps,
            centers,
            scales,
            velocity if fixed_offsets is None else fixed_offsets,
            delta,
        )
        return -float(values) if np.isfinite(values) else 1e6

    if fixed_offsets is None:
        params = np.zeros(4)
    else:
        params = min(
            (np.array([x, y]) for x in range(-3, 4) for y in range(-3, 4)), key=cost
        )
    simplex = np.r_[params[None, :], params + np.eye(len(params)) * 0.7]
    result = minimize(
        cost,
        params,
        method="Nelder-Mead",
        bounds=[(-3, 3), (-3, 3)] + ([(-5, 5), (-5, 5)] if len(params) == 4 else []),
        options={"initial_simplex": simplex, "xatol": 1e-4, "maxiter": 1000},
    )
    return result.x, -result.fun


def velocity_plane(wcs, point, vector):
    ra, dec = wcs.pixel_to_world_values(*point)
    a, b = wcs.pixel_to_world_values(*(point + vector))
    return np.array([(a - ra) * np.cos(np.deg2rad(dec)), b - dec]) * 3600


def grid_controls(maps, centers, scales, shifts):
    # Apply the same small position and velocity search to each trial.
    pos = np.array([(x, y) for x in (-2, 0, 2) for y in (-2, 0, 2)])
    vel = np.array([(x, y) for x in (-4, 0, 4) for y in (-4, 0, 4)])
    grid = [combined(maps, centers, scales, v, shifts + p) for v in vel for p in pos]
    complete = np.isfinite(grid).all(axis=0)
    count = np.max(np.where(np.isfinite(grid), grid, -np.inf), axis=0)
    return count, complete


def night(archive, forecast, day, index, train):
    ids = (*train, HELD) if day == 20 else train
    frames, ref, nref = read(archive, index, day, ids)
    mapping = {row["visit"]: (i, row) for i, row in enumerate(forecast["visits"])}
    sky = np.median([row["sky"] for row in forecast["grid"]], axis=0)
    wcs = frames[ids[0]][1]
    xy = np.array([wcs.world_to_pixel_values(*sky[mapping[v][0]]) for v in ids])
    t = frames[train[0]][2]
    hour = np.array([(frames[v][2] - t).to_value("hour") for v in ids])
    hour -= hour[:3].mean()
    velocity = np.linalg.lstsq(np.c_[np.ones(3), hour[:3]], xy[:3], rcond=None)[0][1]

    maps, raw, stationary = [], [], []
    noise, raw_noise, stationary_noise = [], [], []
    for visit in ids:
        image, _, _, seconds, _ = frames[visit]
        sigma = mapping[visit][1]["seeing"] / (2.355 * SCALE)
        trail = velocity * seconds / 3600
        fmap, rms = filter_image(image - ref, sigma, trail)
        rmap, rrms = filter_image(image, sigma, trail)
        smap, srms = filter_image(image - ref, sigma, np.zeros(2))
        maps.append(fmap)
        noise.append(rms)
        raw.append(rmap)
        raw_noise.append(rrms)
        stationary.append(smap)
        stationary_noise.append(srms)
    noise, raw_noise = np.asarray(noise), np.asarray(raw_noise)
    centers = np.stack([xy, np.tile(hour[:, None], (1, 2))], axis=1)
    p, fitted = fit_track(maps[:3], centers[:3], noise[:3])
    _, static_score = fit_track(
        stationary[:3], centers[:3], np.array(stationary_noise[:3]), -velocity
    )
    _, reverse_score = fit_track(maps[:3], centers[:3], noise[:3], -2 * velocity)
    raw_fit, raw_score = fit_track(raw[:3], centers[:3], raw_noise[:3])
    offsets = np.array(
        [
            (x, y)
            for x in range(-130, 131, 10)
            for y in range(-130, 131, 10)
            if math.hypot(x, y) >= 20
        ]
    )
    shifts = np.vstack([np.zeros(2), offsets])
    peaks, complete = grid_controls(maps[:3], centers[:3], noise[:3], shifts)
    exact = combined(maps[:3], centers[:3], noise[:3], np.zeros(2), shifts)

    measurements = []
    for i, visit in enumerate(ids):
        point = xy[i] + p[:2] + hour[i] * p[2:]
        if visit == HELD:
            prediction_scores = sample(maps[i], point + shifts) / noise[i]
            orbit_scores = sample(maps[i], xy[i] + shifts) / noise[i]
            row = dict(
                prediction_ra_dec=wcs.pixel_to_world_values(*point),
                fixed_orbit_rank=[
                    int(np.sum(orbit_scores[1:] >= orbit_scores[0])),
                    int(np.isfinite(orbit_scores[1:]).sum()),
                ],
                own_night_prediction_rank=[
                    int(np.sum(prediction_scores[1:] >= prediction_scores[0])),
                    int(np.isfinite(prediction_scores[1:]).sum()),
                ],
            )
        else:
            # Search each image independently only for the astrometric cross-check.
            objective = lambda delta: -float(sample(maps[i], point + delta))
            result = minimize(
                objective,
                np.zeros(2),
                method="Powell",
                bounds=[(-2, 2), (-2, 2)],
                options={"xtol": 1e-4},
            )
            peak = point + result.x
            row = dict(
                centroid_ra_dec=wcs.pixel_to_world_values(*peak),
                centroid_minus_orbit_arcsec=velocity_plane(wcs, xy[i], peak - xy[i]),
                centroid_score=-result.fun / noise[i],
            )
        measurements.append(
            dict(
                visit=visit,
                utc=frames[visit][2].isot,
                fits_sha256=frames[visit][4],
                orbit_ra_dec=sky[mapping[visit][0]],
                orbit_score=float(sample(maps[i], xy[i]) / noise[i]),
                track_prediction_score=float(sample(maps[i], point) / noise[i]),
                raw_at_orbit_score=float(sample(raw[i], xy[i]) / raw_noise[i]),
                **row,
            )
        )
    result = dict(
        reference_warps=nref,
        forecast_velocity_east_north_arcsec_per_hour=velocity_plane(
            wcs, xy[0], velocity
        ),
        fitted_velocity_east_north_arcsec_per_hour=velocity_plane(
            wcs, xy[0], velocity + p[2:]
        ),
        raw_fitted_velocity_east_north_arcsec_per_hour=velocity_plane(
            wcs, xy[0], velocity + raw_fit[2:]
        ),
        fitted_offset_east_north_arcsec=velocity_plane(wcs, xy[0], p[:2]),
        score_exact=exact[0],
        score_fit=fitted,
        score_static=static_score,
        score_reverse=reverse_score,
        score_raw_fit=raw_score,
        score_grid=peaks[0],
        exact_controls_as_high=int(np.sum(exact[1:] >= exact[0])),
        exact_controls=int(np.isfinite(exact[1:]).sum()),
        grid_controls_as_high=int(np.sum(peaks[1:][complete[1:]] >= peaks[0])),
        grid_controls=int(complete[1:].sum()),
        measurements=measurements,
    )
    holdout = (maps[-1], noise[-1], wcs, shifts) if day == 20 else None
    return result, peaks, complete, exact, holdout


def refit(measurements, forecast, holdout):
    # Adjust the transverse position and speed of one representative bound
    # orbit using only the six image centroids. Keep the weakly measured
    # distance and radial speed at the starting example's values.
    selected = min(
        (g for g in forecast["grid"] if g["radial_sample"] == 0),
        key=lambda g: abs(g["au"] - 40),
    )
    obs = json.loads((TARGET / "data/observer.json").read_text())
    indices = [
        6
        + next(i for i, v in enumerate(forecast["visits"]) if v["visit"] == m["visit"])
        for m in measurements
    ]
    dt, observer = np.array(obs["days"])[indices], np.array(obs["au"])[indices]
    ra, dec = np.deg2rad(
        np.array([m.get("centroid_ra_dec", m["orbit_ra_dec"]) for m in measurements]).T
    )
    sky = np.c_[np.cos(ra) * np.cos(dec), np.sin(ra) * np.cos(dec), np.sin(dec)]
    east = np.c_[-np.sin(ra), np.cos(ra), np.zeros(len(ra))]
    north = np.c_[-np.cos(ra) * np.sin(dec), -np.sin(ra) * np.sin(dec), np.cos(dec)]
    basis = np.stack([east, north], axis=1)
    state = np.array(selected["state"])
    design = np.c_[np.ones(6), dt[:6] - selected["au"] / 173.145]
    for _ in range(5):
        delta = ray(state, dt[:6], observer[:6]) - sky[:6]
        offset = np.einsum("ijk,ik->ij", basis[:6], delta) * selected["au"]
        state -= (np.linalg.lstsq(design, offset, rcond=None)[0] @ basis[0]).ravel()
    predictions = ray(state, dt, observer)
    residuals = (predictions[:6] - sky[:6]) * ARCSEC
    x, y, z = predictions[-1]
    ra_dec = np.rad2deg([np.arctan2(y, x), np.arcsin(z)])
    image, noise, wcs, shifts = holdout
    values = (
        sample(image, np.array(wcs.world_to_pixel_values(*ra_dec)) + shifts) / noise
    )
    return dict(
        **info(state),
        state=state,
        rms_arcsec=float(np.sqrt(np.mean(np.sum(residuals**2, axis=1)))),
        per_visit_arcsec=np.linalg.norm(residuals, axis=1),
        held_out_ra_dec=ra_dec,
        held_out_score=values[0],
        held_out_rank=[
            int(np.sum(values[1:] >= values[0])),
            int(np.isfinite(values[1:]).sum()),
        ],
    )


def grades(a, b):
    return dict(
        as_high=int(np.sum((a[1:] >= a[0]) & (b[1:] >= b[0]))),
        controls=len(a) - 1,
        thresholds=[a[0], b[0]],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    forecast = json.loads((TARGET / "forecast.json").read_text())
    with tarfile.open(args.archive) as archive:
        results = [night(archive, forecast, *entry) for entry in NIGHTS]
    a, b = results
    complete = a[2] & b[2]
    fixed = np.isfinite(a[3]) & np.isfinite(b[3])
    assert complete[0] and fixed[0]
    grid18 = a[1][1:][a[2][1:]]
    grid20 = b[1][1:][b[2][1:]]
    orbit = refit(a[0]["measurements"] + b[0]["measurements"], forecast, b[4])
    output = {
        "march18": a[0],
        "march20": b[0],
        "same_translation_search_grid": grades(a[1][complete], b[1][complete]),
        "same_translation_exact": grades(a[3][fixed], b[3][fixed]),
        "independent_patch_search_grid": dict(
            as_high=int(np.sum(grid18 >= a[1][0]) * np.sum(grid20 >= b[1][0])),
            controls=grid18.size * grid20.size,
        ),
        "bound_orbit_refit": orbit,
    }
    (HERE / "results.json").write_text(
        json.dumps(output, indent=2, default=lambda x: x.tolist(), allow_nan=False)
        + "\n"
    )


if __name__ == "__main__":
    main()
