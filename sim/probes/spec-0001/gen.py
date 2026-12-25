"""Write the netlists and klt sim requests of the record-0001 probes (README.md)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "sky130_fd_pr__nfet_g5v0d10v5"
P = "sky130_fd_pr__pfet_g5v0d10v5"
P45 = {"process": ["tt", "ss", "ff", "sf", "fs"], "temperature_c": [-40, 27, 125],
       "supply_v": {"vvin": [2.97, 3.30, 3.63]}}
N0 = {"process": ["tt"], "temperature_c": [27], "supply_v": {"vvin": [3.30]}}


def emit(name, cards, analysis, corners, measures, params=None):
    (HERE / f"{name}.spice").write_text(f"* record 0001 probe: {name}\n" + "\n".join(cards) + "\n")
    grid = dict(corners)
    if params:
        grid["params"] = params
    request = {"netlist": f"{name}.spice",
               "models": {"pdk": "sky130A", "lib": "libs.tech/combined/sky130.lib.spice"},
               "corners": grid, "analysis": analysis, "measurements": measures,
               "options": {"ngspice_init": ["set ngbehavior=hsa", "set ng_nomodcheck", "option klu",
                                            "set numdgt=12", "set measureprec=12"]}}
    (HERE / f"{name}.request.json").write_text(json.dumps(request, indent=1) + "\n")


def expr(name, e):
    return {"name": name, "expr": e, "unit": "SI"}


def meas(name, card):
    return {"name": name, "spice": f".meas tran {name} {card}", "unit": "SI"}


# --- screen: input-switch resistance and junction currents (B.2; F5, F7)
cards, m = ["vvin vin 0 3.3"], []
for tag, gate in (("g500", 5.0), ("g5138", 5.1375), ("g530", 5.30)):
    cards += [f"vd_{tag} d_{tag} vin 0.05", f"vg_{tag} g_{tag} 0 {gate}",
              f"xn_{tag} d_{tag} g_{tag} vin 0 {N} w=100 l=0.5"]
    m.append(expr(f"rho_n_{tag}_ohm_um", f"0.05/(-i(vd_{tag}))*100"))
for tag, v in (("03", 0.3), ("05", 0.5)):
    cards += [f"vbn{tag} bn{tag} 0 {v}", f"xn{tag} 0 0 0 bn{tag} {N} w=100 l=0.5",
              f"vpf{tag} pf{tag} 0 {v}", f"xp{tag} pf{tag} pf{tag} 0 0 {P} w=100 l=0.5"]
    m += [expr(f"i_nbody_{tag}_a", f"abs(i(vbn{tag}))/2"), expr(f"i_pwell_{tag}_a", f"abs(i(vpf{tag}))")]
emit("screen", cards, {"kind": "op", "args": ""}, P45, m)

# --- off state (B.3): output held at 5.0 V, VIN 0 or 3.3 V
emit("off-state", [
    "vvin vin 0 3.3", "vhold vout 0 5.0",
    f"xn1 n1 n2 vin 0 {N} w=100 l=0.5 m=15", f"xn2 n2 n1 vin 0 {N} w=100 l=0.5 m=15",
    f"xp1 n1 vout vout vout {P} w=100 l=0.5 m=10", f"xp2 n2 vout vout vout {P} w=100 l=0.5 m=10",
    "c1 n1 0 500p", "c2 n2 0 500p",
    f"xd1 n1 vin 0 0 {N} w=50 l=0.5", f"xd2 n2 vin 0 0 {N} w=50 l=0.5",
    f"xpre vout well vin well {P} w=100 l=0.5 m=10",
    f"xs1 well vout vin well {P} w=10 l=0.5", f"xs2 well vin vout well {P} w=10 l=0.5",
], {"kind": "op", "args": ""}, {"process": ["tt"], "temperature_c": [27], "supply_v": {"vvin": [0, 3.3]}},
    [expr("i_holdup_a", "-i(vhold)"), expr("v_n1", "v(n1)")])

# --- two-phase staged delivery (B.4 extended to both phases; F8)
TH = 1000 / 24 / 2  # half period at 24 MHz, in ns
for name, corners, vout, vdrv in (
        ("two-phase-n0", N0, 5.0, 2.248),
        ("two-phase-lowline", {"process": ["ss", "fs"], "temperature_c": [125],
                               "supply_v": {"vvin": [2.97]}}, 5.1375, 2.920)):
    cards = ["vvin vin 0 3.3", f"vout vout 0 {vout}"]
    for i, t0 in ((1, 0.0), (2, TH)):
        lift = vdrv - (2.248 - 1.81)
        # pre-lift 1..2 ns, hold, ramp 3.5..4.5 ns, fall over the next half's first ns
        cards += [
            f"va{i} a{i} 0 pulse(0 {lift:.4f} {t0 + 1:.4f}n 1n 1n {TH - 2:.4f}n {2 * TH:.4f}n)",
            f"vb{i} drv{i} a{i} pulse(0 {vdrv - lift:.4f} {t0 + 3.5:.4f}n 1n 1n {TH - 4.5:.4f}n {2 * TH:.4f}n)",
            f"rd{i} drv{i} b{i} 10",
            f"vg{i} g{i} 0 pulse({vout} 0 {t0 + 2.5:.4f}n 0.5n 0.5n {TH - 4.0:.4f}n {2 * TH:.4f}n)",
            f"c{i} n{i} b{i} 500p", f"cbp{i} b{i} 0 10p", f"cfn{i} n{i} 0 5p",
            f"xp{i} n{i} g{i} vout vout {P} w=100 l=0.5 m=10",
            f"xn{i} n{i} n{3 - i} vin 0 {N} w=100 l=0.5 m=15",
        ]
    cards += [".ic v(n1)=3.2 v(n2)=3.2 v(b1)=0 v(b2)=0",
              "bm1 m1 0 v=v(n1)-v(vout)", "bm2 m2 0 v=v(n2)-v(vout)"]
    a, b = 38 * TH, 40 * TH  # one full period, after 19 periods
    m = [meas("q_period_c", f"integ i(vout) from={a:.4f}n to={b:.4f}n"),
         meas("q_prev_period_c", f"integ i(vout) from={a - 2 * TH:.4f}n to={a:.4f}n"),
         meas("pk_n1_minus_well_v", f"max v(m1) from={a:.4f}n to={b:.4f}n"),
         meas("pk_n2_minus_well_v", f"max v(m2) from={a:.4f}n to={b:.4f}n"),
         meas("min_n1_v", f"min v(n1) from=0 to={b:.4f}n")]
    emit(name, cards, {"kind": "tran", "args": f"2p {b:.4f}n 0 2p uic"}, corners, m)

# --- restart precharge, bottom plates low (B.5)
for name, held, params in (("restart", False, {"v0": [4.1, 5.0, 4.1, 5.0], "iload": [0, 0, 0.01, 0.01]}),
                           ("restart-held", True, {"v0": [4.1, 5.0], "iload": [0, 0]})):
    cards = [".param v0=4.1 iload=0", "vvin vin 0 3.3",
             "ven en 0 pwl(0 1 2.1u 1 2.105u 0)", "vt t 0 pwl(0 0 10u 10)",
             "br r 0 v=min(v(vin)-0.05, 2*v(t))",
             "cout vout 0 1.1n", "bload vout 0 i={iload}*u(v(vout)-0.5)",
             "bmk vin vout i=min(0.018, max(0, (v(vin)-v(vout))/6.8))"]
    if held:
        cards.append("vhold vout 0 {v0}")
    for i in (1, 2):
        cards += [f"bg{i} gd{i} 0 v=v(vout)-v(en)*min(v(vout), max(0, 50*(v(r)-v(n{i}))))",
                  f"rg{i} gd{i} g{i} 2k", f"c{i} n{i} b{i} 500p", f"cbp{i} b{i} 0 10p", f"cfn{i} n{i} 0 5p",
                  f"rb{i} b{i} 0 10", f"xp{i} n{i} g{i} vout vout {P} w=100 l=0.5 m=10",
                  f"xn{i} n{i} n{3 - i} vin 0 {N} w=100 l=0.5 m=15", f"bm{i} m{i} 0 v=v(n{i})-v(vout)"]
    cards.append(".ic v(vout)={v0} v(n1)=0 v(n2)=0 v(b1)=0 v(b2)=0 v(g1)={v0} v(g2)={v0}")
    m = [meas("pk_n1_minus_well_v", "max v(m1)"), meas("pk_n2_minus_well_v", "max v(m2)"),
         meas("n1_handoff_v", "find v(n1) at=2.12u"), meas("vout_handoff_v", "find v(vout) at=2.12u")]
    emit(name, cards, {"kind": "tran", "args": "50p 2.2u 0 50p"}, N0, m,
         params)

# --- pre-charge well as the output crosses the input (B.6; F2)
for name, ic in (("precharge-well-op", None), ("precharge-well-ic", True)):
    cards = ["vvin vin 0 3.3", "vramp ramp 0 pwl(0 0 20u 1)",
             "bout vout 0 v=(v(vin)-0.1)+v(ramp)*(5.0-(v(vin)-0.1))",
             f"xpre vout well vin well {P} w=100 l=0.5 m=10",
             f"xs1 well vout vin well {P} w=10 l=0.5", f"xs2 well vin vout well {P} w=10 l=0.5",
             "bm m 0 v=v(vout)-v(well)"]
    if ic:
        cards.append(".ic v(well)={vw}")
        cards.insert(0, ".param vw=3.3")
    emit(name, cards, {"kind": "tran", "args": "5n 20u 0 5n"}, P45 if not ic else N0,
         [meas("pk_vout_minus_well_v", "max v(m)"), meas("well_start_v", "find v(well) at=0")])
