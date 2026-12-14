"""Show the full March sequence with a single track and a common scale."""

import csv
import json
from measure import inputs
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np
from measure import stack, dates, visits, paths, sample, combine

result = json.loads(Path("scores.json").read_text())
trial = result["selection"]
y, x = np.mgrid[-3:3:151j, -3:3:151j]
offsets = np.c_[x.ravel(), y.ravel()] / 0.168
fig, axes = plt.subplots(1, 5, figsize=(13, 4), facecolor="#f8f7f4")
fig.subplots_adjust(left=0.035, right=0.965, bottom=0.215, top=0.768, wspace=0.065)
fig.text(
    0.035,
    0.93,
    "Topspin   /   Shift-and-stack along one trial orbit, March 2015",
    fontsize=19,
    weight="bold",
    color="#122d42",
)
fig.text(
    0.035,
    0.85,
    "HSC exposures from each night stacked at the orbit's predicted motion. Circles mark the predicted position.",
    fontsize=12,
)
with inputs() as archive, open("measurements.csv", "w") as table:
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(
        [
            "visit",
            "utc",
            "role",
            "forecast_ra_deg",
            "forecast_dec_deg",
            "score",
            "profile_weight",
            "usable",
        ]
    )
    for ax, d, assessment in zip(axes, dates, result["selected"]):
        s = stack(archive, d)
        loc = s["xy"][:, trial, None, :] + offsets
        values = np.array(
            [
                [sample(im, pt[None, :])[0] for im in pair]
                for pt, pair in zip(loc, s["maps"])
            ]
        )
        panel = combine(values[:, 0], values[:, 1]).reshape(x.shape)
        assert np.isclose(panel[75, 75], assessment["score"], atol=1e-5)
        kind = {18: "Original", 20: "Original", 25: "Follow-up"}.get(d, "Candidate")
        for i, k in enumerate(s["indices"]):
            ok = np.isfinite(s["ind"][i, trial, 0])
            writer.writerow(
                [
                    visits[k]["visit"],
                    visits[k]["utc"],
                    kind,
                    *paths[trial, k],
                    round(s["ind"][i, trial, 0], 3) if ok else "",
                    round(s["weight"][i, trial, 0], 4) if ok else "",
                    bool(ok),
                ]
            )
        ax.set_facecolor("#dbdedd")
        ax.imshow(
            panel,
            cmap="magma",
            origin="lower",
            extent=(-3, 3, -3, 3),
            vmin=-2.5,
            vmax=8,
        )
        ax.add_patch(Circle((0, 0), 0.65, color="#66f9da", fill=False, lw=1.2))
        ax.set_xticks([])
        ax.set_yticks([])
        label = {18: "H397677", 20: "H397687"}.get(d, "search")
        ax.set_title(f"{d} Mar  ·  {label}", fontsize=11, weight="bold", color="#143449")
        ax.set_xlabel(f"S/N   {assessment['score']:.2f}", fontsize=12)
        for spine in ax.spines.values():
            spine.set_visible(False)
fig.text(
    0.035,
    0.042,
    "Light gray: missing data. Each panel spans 6″. Counting a new night requires S/N above 5 and separate evidence of motion.",
    fontsize=10.5,
)
fig.text(
    0.035,
    0.004,
    "Subaru HSC-SSP PDR3   /   NAOJ / HSC Collaboration     •     Analysis by Brandon Harvey",
    fontsize=8,
)
fig.savefig("topspin.png", dpi=165)
