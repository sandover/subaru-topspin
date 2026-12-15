"""Replay the orbit and image scores in a temporary directory and check the published results."""

import json
import os
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile

import numpy as np

root = Path(__file__).resolve().parent


def check(actual, expected):
    if isinstance(expected, dict):
        assert actual.keys() == expected.keys()
        for key in expected:
            check(actual[key], expected[key])
    elif isinstance(expected, list):
        assert len(actual) == len(expected)
        for a, b in zip(actual, expected):
            check(a, b)
    elif isinstance(expected, float):
        np.testing.assert_allclose(actual, expected, rtol=1e-5, atol=1e-4)
    else:
        assert actual == expected, (actual, expected)


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    shutil.copytree(root / "data", work / "data")
    for program in ("predict", "measure", "controls", "picture"):
        subprocess.run(
            [sys.executable, str(root / (program + ".py"))],
            cwd=work,
            check=True,
            env=dict(os.environ, MPLBACKEND="Agg"),
        )
    import csv

    for directory in (root, work):
        rows = list(csv.DictReader((directory / "measurements.csv").open()))
        assert len(rows) == len({r["visit"] for r in rows}) == 18
        by_visit = {int(r["visit"]): r for r in rows}
        assert {v for v, r in by_visit.items() if r["in_primary_fit"] == "True"} == {
            23680,
            23710,
            23722,
            24324,
            24336,
            24352,
        }
        assert (
            by_visit[24344]["role"] == "Held out"
            and not by_visit[24344]["original_report"]
        )
        assert by_visit[24344]["used_at_stack_center"] == "True"
        assert all(
            bool(r["original_report"]) == (r["in_primary_fit"] == "True") for r in rows
        )
    for name in ["scores.json", "controls.json"]:
        check(
            json.loads((work / name).read_text()), json.loads((root / name).read_text())
        )

    def sky(directory):
        return [
            g["sky"]
            for g in json.loads((directory / "forecast.json").read_text())["grid"]
        ]

    np.testing.assert_allclose(sky(work), sky(root), atol=1e-7, rtol=0)
    print("Passed. The orbit grid, night scores and control counts agree.")
