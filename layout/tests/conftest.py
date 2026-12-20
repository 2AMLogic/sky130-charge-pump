"""Import path for the layout tests: ``layout/`` (toolchain_pin), ``layout/smoke``
(run_smoke) and ``sim/`` (the harness the layout pin and the smoke runner read)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for path in (ROOT / "layout", ROOT / "layout" / "smoke", ROOT / "sim"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
