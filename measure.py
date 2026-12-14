"""Score Topspin trial paths at the original HSC exposure midpoints."""

from contextlib import nullcontext
import json
import sys
import tarfile
import warnings
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from scipy.signal import fftconvolve

forecast = json.loads(Path("forecast.json").read_text())
grid = forecast["grid"]
visits = forecast["visits"]
dates = [16, 18, 20, 22, 25]
paths = np.array([g["sky"] for g in grid])
# Use the same sky translations for selection and prediction.
shifts = np.array(
    [(0, 0)]
    + [
        (x, y)
        for x in range(-120, 121, 10)
        for y in range(-120, 121, 10)
        if np.hypot(x, y) > 20
    ]
)
warnings.filterwarnings("ignore", message="All-NaN slice encountered")


def read(archive, day):
    target = {}
    refs = []
    for m in archive:
        group = int(m.name.split("/")[1].split("-")[0])
        if group != 2 + dates.index(day):
            continue
        with fits.open(archive.extractfile(m), memmap=False) as h:
            w = WCS(h[1].header)
            head = h[0].header
            stamp = Time(head["DATE-AVG"], scale=head["TIMESYS"].lower()).utc
            visit = int(Path(m.name).stem.split("-")[-1])
            bits = sum(
                1 << v
                for k, v in h[2].header.items()
                if k.startswith("MP_")
                and k not in ("MP_DETECTED", "MP_DETECTED_NEGATIVE")
            )
            good = (h[2].data.astype(int) & bits) == 0
            good &= np.isfinite(h[3].data) & (h[3].data > 0)
            im = np.where(good, h[1].data.astype(float), np.nan)
            if stamp.isot[:10] == f"2015-03-{day}":
                target[visit] = (im, w)
            elif head["EXPTIME"] >= 100 and good.any():
                refs.append(im)
    ref = np.nanmedian(refs, axis=0)
    ref[np.isfinite(refs).sum(axis=0) < 3] = np.nan
    return target, ref


def kernel(width, trail):
    y, x = np.mgrid[-12:13, -12:13]
    p = sum(
        np.exp(-((x - t * trail[0]) ** 2 + (y - t * trail[1]) ** 2) / (2 * width**2))
        for t in np.linspace(-3 / 7, 3 / 7, 7)
    )
    return p / p.sum()


def matched(diff, p):
    # Fit constant flux over unmasked pixels. Normalize by local profile weight.
    valid = np.isfinite(diff)
    power = fftconvolve(valid.astype(float), p**2, mode="same")
    num = fftconvolve(np.where(valid, diff - np.nanmedian(diff), 0), p, mode="same")
    power[power < 0.5 * np.sum(p**2)] = np.nan
    sn = num / np.sqrt(power)
    noise = np.nanmedian(abs(sn - np.nanmedian(sn))) * 1.4826
    return (sn - np.nanmedian(sn)) / noise, np.sqrt(power) / noise


def sample(image, pos):
    return map_coordinates(image, pos.transpose(2, 0, 1)[::-1], order=1, cval=np.nan)


def combine(sn, wt):
    ok = np.isfinite(sn) & np.isfinite(wt)
    z = np.nansum(sn * wt, axis=0) / np.maximum(
        np.sqrt(np.nansum(wt**2, axis=0)), 1e-12
    )
    z[ok.sum(axis=0) < 3] = np.nan
    return z


def inputs():
    return tarfile.open(sys.argv[1]) if len(sys.argv) > 1 else nullcontext(None)


def reduce(archive, day, ix):
    group, ref = read(archive, day)
    xy = np.array(
        [
            np.array(
                group[visits[i]["visit"]][1].world_to_pixel_values(*paths[:, i].T)
            ).T
            for i in ix
        ]
    )
    elapsed = (Time(visits[ix[-1]]["utc"]) - Time(visits[ix[0]]["utc"])).sec
    velocity = np.median(xy[-1] - xy[0], axis=0) / elapsed
    maps = []
    for i in ix:
        v = visits[i]
        img, w = group[v["visit"]]
        p = kernel(v["seeing"] / (0.168 * 2.355), velocity * v["exposure_seconds"])
        maps.append(matched(img - ref, p))

    headers = [
        group[visits[i]["visit"]][1].to_header(relax=True).tostring() for i in ix
    ]
    np.savez_compressed(
        f"data/march{day}.npz", headers=headers, maps=np.asarray(maps, dtype=np.float32)
    )


def stack(archive, day):
    ix = [i for i, v in enumerate(visits) if v["utc"][:10] == f"2015-03-{day}"]
    if archive is not None:
        reduce(archive, day, ix)
    with np.load(f"data/march{day}.npz", allow_pickle=False) as saved:
        maps = saved["maps"].astype(float)
        wcs = [WCS(fits.Header.fromstring(str(h))) for h in saved["headers"]]
    xy = np.array(
        [np.array(w.world_to_pixel_values(*paths[:, i].T)).T for w, i in zip(wcs, ix)]
    )

    def evaluate(locations, offsets):
        results = np.array(
            [
                [sample(img, pt[:, None] + offsets) for img in pair]
                for pt, pair in zip(locations, maps)
            ]
        )
        return combine(results[:, 0], results[:, 1]), results[:, 0], results[:, 1]

    scores, ind, weight = evaluate(xy, shifts)
    mid = xy.mean(axis=0)
    fixed, _, _ = evaluate(np.broadcast_to(mid, xy.shape), shifts[:1])
    reverse, _, _ = evaluate(2 * mid - xy, shifts[:1])
    return dict(
        z=scores,
        ind=ind,
        weight=weight,
        fixed=fixed[:, 0],
        reverse=reverse[:, 0],
        xy=xy,
        indices=ix,
        maps=maps,
    )


def choose(z):
    best = np.argmax(np.where(np.isfinite(z), z, -np.inf), axis=0)
    return best


def assess(day, selection, stacks):
    selected = choose(selection)
    d = stacks[day]
    index = selected[0]
    vals = d["z"][selected, np.arange(len(shifts))]
    ok = np.isfinite(vals[1:]) & np.isfinite(selection[:, 1:]).any(axis=0)
    controls = vals[1:][ok]
    return dict(
        day=day,
        trial=int(index),
        au=grid[index]["au"],
        score=vals[0],
        frames=d["ind"][:, index, 0],
        fixed=d["fixed"][index],
        reverse=d["reverse"][index],
        controls=len(controls),
        as_high=int(np.sum(controls >= vals[0])) if np.isfinite(vals[0]) else None,
    )


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, np.ndarray)):
        return [clean(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return round(float(x), 6) if np.isfinite(x) else None
    return x


if __name__ == "__main__":
    with inputs() as archive:
        stacks = {day: stack(archive, day) for day in dates}
    a, b = stacks[16]["z"], stacks[22]["z"]
    joint = (a + b) / np.sqrt(2)
    best = choose(joint)
    report = {
        "grid_size": len(grid),
        "selection": int(best[0]),
        "joint": joint[best[0], 0],
        "cross": [assess(22, a, stacks), assess(16, b, stacks)],
        "selected": [assess(day, joint, stacks) for day in dates],
    }
    report["control_joint"] = int(
        np.sum(joint[best, np.arange(len(shifts))][1:] >= report["joint"])
    )
    report["valid_joint"] = int(np.isfinite(joint[:, 1:]).any(axis=0).sum())
    report["march25_valid_grid"] = int(np.isfinite(stacks[25]["z"][:, 0]).sum())
    print(clean(report))
    Path("scores.json").write_text(json.dumps(clean(report), indent=2) + "\n")
