"""Print min/max (with corner) of every measurement in the committed reports."""
import json
import sys
from pathlib import Path


def tangent_threshold(samples):
    """Extrapolate the highest centered slope of |Id| to zero current."""
    slopes = [
        ((high_i - low_i) / (high_v - low_v), v, current)
        for (low_v, low_i), (v, current), (high_v, high_i)
        in zip(samples, samples[1:], samples[2:])
    ]
    gm, voltage, current = max(slopes)
    return voltage - current / gm


def summarize(path):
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

    if Path(path).name == "threshold-binned.json":
        for tag in ("n", "p"):
            samples = sorted(
                (int(name.split("_")[1]) / 1000, abs(values[0][0]))
                for name, values in rows.items() if name.startswith(f"{tag}_")
            )
            print(f"  {tag} tangent threshold: {tangent_threshold(samples):.6f} V")


if __name__ == "__main__":
    for path in sys.argv[1:] or sorted((Path(__file__).parent / "reports").glob("*.json")):
        summarize(path)
