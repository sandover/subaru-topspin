"""Compare public OrbitSift astrometry with the six isolated Subaru positions."""

from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import sys
import tarfile
from math import asin, cos, degrees, radians, sin, sqrt

HERE = Path(__file__).resolve().parent


def read_targets():
    records = json.loads((HERE.parent / "data/catalog.json").read_text())["epochs"]
    mjd_zero = datetime(1858, 11, 17, tzinfo=timezone.utc)
    for label, positions in records.items():
        for position in positions:
            epoch = mjd_zero + timedelta(days=position["t"])
            ra, dec = position["radec"]
            yield label, epoch, ra, dec


def read_supplement(source):
    with tarfile.open(source) as archive:
        for member in archive:
            if not member.name.startswith("anc/") or not member.name.endswith(".psv"):
                continue
            fieldnames = []
            for line in archive.extractfile(member).read().decode().splitlines():
                if line.startswith(("#", "!")) or not line.strip():
                    continue
                values = line.split("|")
                if "obsTime" in values:
                    fieldnames = values
                    continue
                row = dict(zip(fieldnames, values))
                code = (
                    row.get("trkSub") or row.get("provID") or row.get("permID")
                ).strip()
                epoch = datetime.fromisoformat(
                    row["obsTime"].strip().replace("Z", "+00:00")
                )
                yield (
                    member.name,
                    code,
                    row["stn"].strip(),
                    epoch,
                    float(row["ra"]),
                    float(row["dec"]),
                )


def separation(ra, dec, candidate_ra, candidate_dec):
    angle = sin(radians(dec - candidate_dec) / 2) ** 2
    angle += (
        cos(radians(dec))
        * cos(radians(candidate_dec))
        * sin(radians(ra - candidate_ra) / 2) ** 2
    )
    return 7200 * degrees(asin(min(1, sqrt(angle))))


def main():
    source = Path(sys.argv[1])
    measurements = list(read_supplement(source))
    results = []
    for label, epoch, ra, dec in read_targets():
        same_day = []
        for filename, code, station, cand_epoch, cand_ra, cand_dec in measurements:
            if epoch.date() == cand_epoch.date():
                same_day.append(
                    {
                        "file": filename,
                        "code": code,
                        "station": station,
                        "utc": cand_epoch.isoformat(),
                        "offset_seconds": (cand_epoch - epoch).total_seconds(),
                        "separation_arcsec": separation(ra, dec, cand_ra, cand_dec),
                    }
                )
        results.append(
            {
                "label": label,
                "utc": epoch.isoformat(),
                "same_day_rows": len(same_day),
                "nearest_same_day": min(
                    same_day, key=lambda row: row["separation_arcsec"], default=None
                ),
                "matches": [
                    row
                    for row in same_day
                    if abs(row["offset_seconds"]) <= 120
                    and row["separation_arcsec"] <= 3
                ],
            }
        )
    print(
        json.dumps(
            {
                "source": "https://arxiv.org/src/2611.14330v5",
                "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                "files": len({row[0] for row in measurements}),
                "measurements": len(measurements),
                "identifiers": len({row[1] for row in measurements}),
                "subaru_measurements": sum(row[2] == "T09" for row in measurements),
                "targets": results,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
