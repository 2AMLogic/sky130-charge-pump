"""Print min/max (with corner) of every measurement in the committed reports."""
import json
import sys
from pathlib import Path

for path in sys.argv[1:] or sorted(map(str, (Path(__file__).parent / "reports").glob("*.json"))):
    corners = json.loads(Path(path).read_text())["corners"]
    rows = {}
    for corner in corners:
        for m in corner["measurements"]:
            if m.get("value") is not None:
                rows.setdefault(m["name"], []).append((m["value"], corner["corner_id"]))
    print(f"== {Path(path).name}: {len(corners)} unit(s), statuses {sorted({c['status'] for c in corners})}")
    for name, values in rows.items():
        lo, hi = min(values), max(values)
        print(f"  {name} (n={len(values)}): min {lo[0]:.6g} [{lo[1]}]  max {hi[0]:.6g} [{hi[1]}]")
