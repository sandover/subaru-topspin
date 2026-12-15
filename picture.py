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
fig.subplots_adjust(left=0.035, right=0.965, bottom=0.26, top=0.768, wspace=0.065)
fig.text(
    0.035,
    0.93,
    "Two reported nights and three searches   /   March 2015",
    fontsize=19,
    weight="bold",
    color="#122d42",
)
fig.text(
    0.035,
    0.85,
    "Subaru HSC   /   One trial orbit   •   North up, east left   •   Each field spans 6″",
    fontsize=12,
)
with inputs() as archive, open("measurements.csv", "w") as table:
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(
        [
            "visit",
            "utc",
            "role",
            "original_report",
            "in_primary_fit",
            "used_at_stack_center",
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
        reports = {
            23680: "H397677",
            23710: "H397677",
            23722: "H397677",
            24324: "H397687",
            24336: "H397687",
            24352: "H397687",
        }
        for i, k in enumerate(s["indices"]):
            ok = np.isfinite(s["ind"][i, trial, 0])
            visit = visits[k]["visit"]
            report = reports.get(visit, "")
            kind = (
                "Original"
                if report
                else "Held out"
                if visit == 24344
                else "Follow-up"
                if d == 25
                else "Candidate"
            )
            writer.writerow(
                [
                    visits[k]["visit"],
                    visits[k]["utc"],
                    kind,
                    report,
                    bool(report),
                    bool(ok and np.isfinite(s["weight"][i, trial, 0])),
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

        ax.set_xticks([])
        ax.set_yticks([])
        label = {
            18: "r · Report",
            20: "i · Report",
            16: "z · Test",
            22: "NB0921 · Test",
            25: "NB0921 · Test",
        }[d]
        ax.set_title(
            f"{d} Mar  ·  {label}",
            fontsize=11,
            weight="bold",
            color="#006857" if d in (18, 20) else "#704020",
        )
        ax.set_xlabel(f"S/N   {assessment['score']:.2f}", fontsize=12)
        for spine in ax.spines.values():
            spine.set_visible(False)
fig.text(
    0.035,
    0.071,
    "Gray marks missing data. Only March 18 and 20 supply positions for this fit.",
    fontsize=10.5,
)
fig.text(
    0.035,
    0.027,
    "Subaru HSC-SSP PDR3   /   NAOJ / HSC Collaboration     •     Analysis by Brandon Harvey",
    fontsize=8,
)
fig.savefig("unmarked.png", dpi=165)
for ax in axes:
    ax.add_patch(Circle((0, 0), 0.65, color="#66f9da", fill=False, lw=1.2))
fig.savefig("topspin.png", dpi=165)
