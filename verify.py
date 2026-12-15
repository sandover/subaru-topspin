"""Replay the archived Subaru maps and the local catalog comparison."""

import hashlib
from pathlib import Path


import subprocess
import sys

for line in Path("SHA256SUMS").read_text().splitlines():
    digest, name = line.split("  ", 1)
    if hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest:
        raise ValueError(f"Changed input: {name}")

for script in ("replay.py", "neighbors.py"):
    subprocess.run([sys.executable, script], check=True)

from check_tables import check as check_exports
check_exports()
