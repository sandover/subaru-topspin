"""Plant artificial trails on nearby sky and recover them at the predicted motion."""

import json
import sys
import tarfile
from pathlib import Path

import numpy as np
from astropy.time import Time
from scipy.ndimage import map_coordinates

from measure import read, visits, paths, matched, kernel, clean, combine


def test(day, archive, index):
    data, ref = read(archive, day)
    ix = [i for i, v in enumerate(visits) if v["utc"][:10] == f"2015-03-{day}"]
    xy = np.array(
        [
            data[visits[i]["visit"]][1].world_to_pixel_values(*paths[index, i])
            for i in ix
        ]
    )
    elapsed = (Time(visits[ix[-1]]["utc"]) - Time(visits[ix[0]]["utc"])).sec
    speed = (xy[-1] - xy[0]) / elapsed
    offsets = np.array(
        [(x, y) for x in range(-108, 109, 24) for y in range(-108, 109, 24)]
    )
    results = []
    for mag in (None, 24.5, 25, 25.5, 26, 26.5):
        measured = []
        for i, center in zip(ix, xy):
            v = visits[i]
            im = data[v["visit"]][0] - ref
            width = v["seeing"] / (0.168 * 2.355)
            trail = speed * v["exposure_seconds"]
            pos = center + offsets
            if mag:
                y, x = np.mgrid[-11:12, -11:12]
                for pt in pos:
                    col, row = np.rint(pt).astype(int)
                    a, b = pt - [col, row]
                    template = sum(
                        np.exp(
                            -((x - a - q * trail[0]) ** 2 + (y - b - q * trail[1]) ** 2)
                            / (2 * width**2)
                        )
                        for q in np.linspace(-0.45, 0.45, 10)
                    )
                    im[row - 11 : row + 12, col - 11 : col + 12] += (
                        template / template.sum() * v["fluxmag0"] * 10 ** (-0.4 * mag)
                    )
            measured.append(
                [
                    map_coordinates(m, pos[:, ::-1].T, order=1)
                    for m in matched(im, kernel(width, trail))
                ]
            )
        values = np.array(measured)
        z = combine(values[:, 0], values[:, 1])
        results.append(
            dict(
                mag=mag,
                valid=int(np.isfinite(z).sum()),
                above5=int(np.sum(z >= 5)),
                median=np.nanmedian(z),
            )
        )
    return results


with tarfile.open(sys.argv[1]) as archive:
    index = json.loads(Path("scores.json").read_text())["selection"]
    report = {d: test(d, archive, index) for d in [16, 22, 25]}
    print(clean(report))
    Path("injections.json").write_text(json.dumps(clean(report), indent=2) + "\n")
