"""Pair different sky patches across nights to test false coincidences."""

import json
from measure import inputs
from pathlib import Path

import numpy as np
from measure import stack, clean

with inputs() as archive:
    a, b = [stack(archive, d)["z"] for d in [16, 22]]


def compare(x, y):
    peak = np.nanmax((x[:, 0] + y[:, 0]) / np.sqrt(2))
    weaker = np.nanmax(np.minimum(x[:, 0], y[:, 0]))
    # Exclude shifts without complete orbit coverage on either date.
    x = x[:, 1:][:, np.isfinite(x[:, 1:]).all(axis=0)]
    y = y[:, 1:][:, np.isfinite(y[:, 1:]).all(axis=0)]
    high, both = [], []
    for i in range(0, x.shape[1], 20):
        block = x[:, i : i + 20, None]
        high.append(np.max(block + y[:, None, :], axis=0) >= peak * np.sqrt(2))
        both.append(np.max(np.minimum(block, y[:, None, :]), axis=0) >= weaker)
    high, both = np.vstack(high), np.vstack(both)
    return dict(
        march16=x.shape[1],
        march22=y.shape[1],
        pairs=x.shape[1] * y.shape[1],
        combined_score=peak,
        as_high=int(high.sum()),
        patches_high=[int(high.any(axis=i).sum()) for i in (1, 0)],
        weaker_night=weaker,
        as_high_both=int(both.sum()),
        patches_both=[int(both.any(axis=i).sum()) for i in (1, 0)],
    )


report = clean(compare(a, b))
print(report)
Path("controls.json").write_text(json.dumps(report, indent=2) + "\n")
