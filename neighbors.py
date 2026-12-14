"""Compare two-night motions in the same field of the MPC isolated file."""

import csv
import gzip
import hashlib
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np

table = Path("data/neighbors.csv")


def extract(source):
    groups = defaultdict(list)
    with gzip.open(source, "rt", encoding="latin1") as f:
        for s in f:
            if s[77:80] != "T09" or s[15:25] not in ("2015 03 18", "2015 03 20"):
                continue
            name = s[5:12].strip()
            if not name or s[14] != "C":
                continue
            h, m, sec = map(float, s[32:44].split())
            d, minutes, seconds = map(float, s[45:56].split())
            ra = 15 * (h + m / 60 + sec / 3600)
            dec = (d + minutes / 60 + seconds / 3600) * (-1 if s[44] == "-" else 1)
            if abs(ra - 151.18) < 1 and abs(dec - 2.97) < 1:
                groups[s[23:25], name].append((float(s[23:32]) * 24, ra, dec))
    with table.open("w") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["day", "id", "hour", "east", "north", "east_rate", "north_rate"])
        for (day, name), rows in sorted(groups.items()):
            t, a, b = np.array(rows).T
            if len(rows) < 3 or np.ptp(t) < 0.5:
                continue
            xy = np.array(
                [(a - 151.18) * 3600 * np.cos(np.deg2rad(2.97)), (b - 2.97) * 3600]
            ).T
            v, center = np.polyfit(t - t.mean(), xy, 1)
            if np.linalg.norm(v) <= 6:
                w.writerow([day, name, *np.round([t.mean(), *center, *v], 6)])
    print(hashlib.sha256(Path(source).read_bytes()).hexdigest())


if len(sys.argv) > 1:
    extract(sys.argv[1])
with table.open() as f:
    rows = list(csv.reader(f))[1:]
a, b = [np.array([r[2:] for r in rows if r[0] == day], float) for day in ("18", "20")]
print(len(a), len(b))
for r in rows:
    if r[1] in ("H397677", "H397687"):
        print(r)
# Compare the endpoint displacement rate with both measured rates.
dt = b[None, :, 0] - a[:, None, 0]
v = (b[None, :, 1:3] - a[:, None, 1:3]) / dt[:, :, None]


def count(offset):
    rate = v + offset / dt[:, :, None]
    diff = np.maximum(
        np.linalg.norm(rate - a[:, None, 3:], axis=2),
        np.linalg.norm(rate - b[None, :, 3:], axis=2),
    )
    return int((diff <= 0.5).sum())


print("actual", count([0, 0]))
rng = np.random.default_rng(397677)
angles = rng.uniform(0, 2 * np.pi, 10000)
radius = np.sqrt(rng.uniform(60**2, 600**2, len(angles)))
shifts = radius[:, None] * np.column_stack([np.cos(angles), np.sin(angles)])
counts = np.array([count(s) for s in shifts])
print(
    "shifted fields with a match", np.count_nonzero(counts), "total pairs", counts.sum()
)
assert (len(a), len(b), count([0,0]), counts.sum()) == (10, 6, 4, 10)
