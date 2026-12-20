"""Import path for the sim tests: ``sim/`` so ``harness`` imports as it does
under ``python3 -m harness.cli``."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for path in (ROOT / "sim", ROOT / "layout"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
