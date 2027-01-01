"""Export the five-port SKY130 subcircuit, or compare it with the checked-in copy.

The export goes through ``klt netlist``, which owns the xschem invocation.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys

DESIGN = Path(__file__).resolve().parent
sys.path.insert(0, str(DESIGN.parents[1] / "sim"))
from harness.pdk import find_pdk


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="compare with the checked-in netlist; exit 3 if it has drifted")
    args = parser.parse_args()
    pdk = find_pdk()
    command = ["klt", "netlist", "charge_pump_nmos.sch", "-o", "charge_pump_nmos.spice",
               "--block", "--relative-paths", "--symbol-path", ".",
               "--pdk", pdk.variant, "--pdk-root", str(pdk.path.parent),
               "--rcfile", str(pdk.path / "libs.tech/xschem/xschemrc")]
    return subprocess.run(command + (["--check"] if args.check else []), cwd=DESIGN).returncode


if __name__ == "__main__":
    raise SystemExit(main())
