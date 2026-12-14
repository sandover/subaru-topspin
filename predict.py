"""Fit ranges and radial speeds to the six reported positions only."""

import json
import csv
from pathlib import Path

import numpy as np
from astropy.time import Time
from scipy.integrate import solve_ivp

ARCSEC = 206264.806247
LIGHT_SPEED = 173.14463267
GM = 0.0002959122082855911 * 1.001342
norm = np.linalg.norm


def ray(state, dt, observer):
    def derivative(t, x):
        return np.r_[x[3:], -GM * x[:3] / norm(x[:3]) ** 3]

    past = solve_ivp(
        derivative,
        (0, min(-1, dt.min() - 1)),
        state,
        dense_output=True,
        method="DOP853",
        rtol=2e-12,
        atol=1e-14,
    )
    future = solve_ivp(
        derivative,
        (0, max(1, dt.max())),
        state,
        dense_output=True,
        method="DOP853",
        rtol=2e-12,
        atol=1e-14,
    )
    emitted = dt
    for _ in range(3):
        r = np.empty_like(observer)
        for sel, orbit in [(emitted < 0, past), (emitted >= 0, future)]:
            if sel.any():
                r[sel] = orbit.sol(emitted[sel])[:3].T
        r -= observer
        lengths = norm(r, axis=1)
        emitted = dt - lengths / LIGHT_SPEED
    return r / lengths[:, None]


def info(state):
    r, v = state.reshape(2, 3)
    h = np.cross(r, v)
    e = norm(np.cross(v, h) / GM - r / norm(r))
    tilt = np.deg2rad(23.4392911)
    inc = np.degrees(np.arccos(h @ [0, -np.sin(tilt), np.cos(tilt)] / norm(h)))
    return {
        "au": norm(r),
        "speed_ratio": norm(v) / np.sqrt(2 * GM / norm(r)),
        "inc_deg": inc,
        "eccentricity": e,
        "perihelion_au": norm(h) ** 2 / GM / (1 + e),
    }


def build():
    visits = json.loads(Path("data/visits.json").read_text())
    obs = json.loads(Path("data/observer.json").read_text())
    with open("data/positions.csv") as f:
        rows = list(csv.DictReader(f))
    times = [float(r["mjd_utc"]) for r in rows] + [Time(v["utc"]).mjd for v in visits]
    assert np.allclose(times, obs["mjd_utc"], rtol=0, atol=1e-9)
    dt, t = np.split(np.array(obs["days"]), [len(rows)])
    o, observer = np.split(np.array(obs["au"]), [len(rows)])
    ra, dec = np.deg2rad(
        np.array([[float(r["ra_deg"]), float(r["dec_deg"])] for r in rows]).T
    )
    sky = np.c_[np.cos(ra) * np.cos(dec), np.sin(ra) * np.cos(dec), np.sin(dec)]
    east = np.c_[-np.sin(ra), np.cos(ra), np.zeros(len(rows))]
    north = np.c_[-np.cos(ra) * np.sin(dec), -np.sin(ra) * np.sin(dec), np.cos(dec)]
    b = np.stack([east, north], axis=1)
    grid = []
    for rho in np.arange(34, 52, 0.25):
        r = o[0] + rho * sky[0]
        v = (o[-1] - o[0] + rho * (sky[-1] - sky[0])) / dt[-1]
        radial = r / np.linalg.norm(r)
        v -= v @ radial * radial
        for speed in np.arange(-3, 3.01, 0.5):
            state = np.r_[r, v + speed * 1e-3 * radial]
            if info(state)["speed_ratio"] > 1.1:
                continue
            # Small angular corrections to the starting position and velocity.
            # Recompute light travel time and gravity on every pass.
            design = np.c_[np.ones(len(dt)), dt - rho / 173.145]
            for i in range(4):
                err = np.einsum("ijk,ik->ij", b, ray(state, dt, o) - sky)
                correction = np.linalg.lstsq(design, err * rho, rcond=None)[0] @ b[0]
                if np.max(abs(correction)) < 1e-11:
                    break
                state -= correction.ravel()
            metrics = info(state)
            if metrics["speed_ratio"] >= 1 or metrics["inc_deg"] >= 90:
                continue
            err = np.linalg.norm(ray(state, dt, o) - sky, axis=1) * ARCSEC
            vec = ray(state, t, observer)
            deg = np.rad2deg(
                np.c_[np.arctan2(vec[:, 1], vec[:, 0]), np.arcsin(vec[:, 2])]
            )
            grid.append(
                dict(
                    **metrics,
                    radial_sample=float(speed),
                    state=state.tolist(),
                    rms=float(np.sqrt(np.mean(err**2))),
                    sky=deg.round(9).tolist(),
                )
            )
    print(len(grid), min(g["rms"] for g in grid), max(g["rms"] for g in grid))
    return dict(visits=visits, grid=grid)


if __name__ == "__main__":
    result = build()
    Path("forecast.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
