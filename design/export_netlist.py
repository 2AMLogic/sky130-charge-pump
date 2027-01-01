"""Export the five-port SKY130 subcircuit, or compare it with the checked-in copy."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

DESIGN = Path(__file__).resolve().parent
sys.path.insert(0, str(DESIGN.parent / "sim"))
from harness.pdk import find_pdk


def export(xschem: str) -> str:
    pdk = find_pdk()
    rc = pdk.path / "libs.tech/xschem/xschemrc"
    with TemporaryDirectory(prefix="charge-pump-xschem-") as scratch:
        subprocess.run(
            [xschem, "-n", "-s", "-x", "-q", "--rcfile", str(rc),
             "--tcl", "append XSCHEM_LIBRARY_PATH :[pwd]; set top_is_subckt 1",
             "-o", scratch, "charge_pump.sch"],
            cwd=DESIGN, check=True,
            env={**os.environ, "PDK_ROOT": str(pdk.path.parent), "PDK": pdk.variant},
        )
        raw = (Path(scratch) / "charge_pump.spice").read_text()
    # Only xschem's machine-specific path comments and standalone deck
    # terminator are omitted. The harness includes this file as a subcircuit.
    lines = [line for line in raw.splitlines()
             if not line.startswith(("** sch_path:", "** sym_path:")) and line.strip().lower() != ".end"]
    return "* Exported from design/charge_pump.sch with xschem.\n" + "\n".join(lines).strip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--xschem", default="xschem", help="xschem executable")
    args = parser.parse_args()
    generated = export(args.xschem)
    output = DESIGN / "charge_pump.spice"
    if args.check:
        if output.read_text() != generated:
            print(f"{output.name} differs from the schematic export", file=sys.stderr)
            return 1
    else:
        output.write_text(generated)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
