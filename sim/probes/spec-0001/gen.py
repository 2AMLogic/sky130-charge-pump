"""Write the netlists and klt sim requests of the record-0001 probes (README.md)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "sky130_fd_pr__nfet_g5v0d10v5"
P = "sky130_fd_pr__pfet_g5v0d10v5"
P45 = {"process": ["tt", "ss", "ff", "sf", "fs"], "temperature_c": [-40, 27, 125],
       "supply_v": {"vvin": [2.97, 3.30, 3.63]}}
N0 = {"process": ["tt"], "temperature_c": [27], "supply_v": {"vvin": [3.30]}}


def emit(name, cards, analysis, corners, measures, params=None, *, model_check=False, deck=None):
    deck = deck or name
    if cards is not None:
        (HERE / f"{deck}.spice").write_text(f"* record 0001 probe: {deck}\n" + "\n".join(cards) + "\n")
    grid = dict(corners)
    if params:
        grid["params"] = params
    init = ["set ngbehavior=hsa"]
    if model_check:
        init.append("set num_threads=1")
    else:
        init.append("set ng_nomodcheck")
    init += ["option klu", "set numdgt=12", "set measureprec=12"]
    request = {"netlist": f"{deck}.spice",
               "models": {"pdk": "sky130A", "lib": "libs.tech/combined/sky130.lib.spice"},
               "corners": grid, "analysis": analysis, "measurements": measures,
               "options": {"ngspice_init": init}}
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

# --- B.8: measured resistance at the actual device biases, with model
# checks on. The pinned library uses a 1 um geometry scale. 25 um by
# 0.5 um is in both devices' wide/short bin, away from its width boundary.
FINGER = "w=25 l=0.5"
N100, P100 = f"{N} {FINGER} m=4", f"{P} {FINGER} m=4"


def point(process, temp, *vin):
    return {"process": [process], "temperature_c": [temp], "supply_v": {"vvin": list(vin)}}


cards, m = ["vvin vin 0 3.30"], []
for tag, gate in (("g500", "5.00"), ("g5138", "5.1375"), ("g515", "5.15"),
                  ("g530", "5.30"), ("rail", "2*v(vin)")):
    cards += [f"vd_{tag} d_{tag} vin 0.05", f"bg_{tag} g_{tag} 0 v={gate}",
              f"xn_{tag} d_{tag} g_{tag} vin 0 {N100}"]
    m.append(expr(f"rho_n_{tag}_ohm_um", f"0.05/(-i(vd_{tag}))*100"))
for tag, high, gate in (("ref", "5.0", "0"), ("max", "5.2", "0"),
                        ("cross", "5.0", "v(vin)"), ("rail", "v(vin)", "0")):
    cards += [f"bsp_{tag} s_{tag} 0 v={high}", f"vgp_{tag} s_{tag} d_p_{tag} 0.05",
              f"bgp_{tag} g_p_{tag} 0 v={gate}", f"vdp_{tag} d_p_{tag} d_ps_{tag} 0",
              f"xp_{tag} d_ps_{tag} g_p_{tag} s_{tag} s_{tag} {P100}"]
    m.append(expr(f"rho_p_{tag}_ohm_um", f"0.05/(-i(vdp_{tag}))*100"))
# D3's large-signal check: reverse body bias from the raised well, at the
# specified current and VOUT ceiling. Compare the actual channel drop.
cards += ["vmax vmax 0 5.20", "vwell well 0 5.45", "itest 0 high 36m",
          f"xpmax vmax 0 high well {P} {FINGER} m=40"]
m += [expr("p_drop_36ma_v", "v(high)-v(vmax)"), expr("p_anode_minus_well_v", "v(high)-v(well)")]
for mv in (300, 500, 700):
    cards += [f"vbn{mv} bn{mv} 0 {mv}m", f"xnb{mv} 0 0 0 bn{mv} {N100}",
              f"vpf{mv} pf{mv} 0 {mv}m", f"xpb{mv} pf{mv} pf{mv} 0 0 {P100}"]
    m += [expr(f"i_nbody_{mv}_a", f"abs(i(vbn{mv}))/2"), expr(f"i_pwell_{mv}_a", f"abs(i(vpf{mv}))")]
emit("screen-binned-tt", cards, {"kind": "op", "args": ""}, point("tt", 27, 2.97, 3.30, 3.63),
     m, model_check=True, deck="screen-binned")
for tag, grid in (("hot", {"process": ["ss", "fs"], "temperature_c": [125], "supply_v": {"vvin": [2.97]}}),
                  ("cold", {"process": ["sf", "ff"], "temperature_c": [-40], "supply_v": {"vvin": [3.63]}})):
    emit(f"screen-binned-{tag}", None, {"kind": "op", "args": ""}, grid, m,
         model_check=True, deck="screen-binned")

# Source-tied bodies for the nominal reference Vth/Cg, as in the historical
# screen. These values are not the threshold of an input device at VIN body bias.
cal = ["vvin vin 0 3.3", "vsweep sweep 0 1.7 ac 1", "vdn d_n 0 0.05",
       "vsp s_p 0 5", "vdp s_p d_p 0.05", "vgn sweep g_n 0", "ep pdrive s_p sweep 0 -1",
       "vgp pdrive g_p 0", f"xn d_n g_n 0 0 {N100}", f"xp d_p g_p s_p s_p {P100}"]
threshold = [
    {"name": f"{tag}_{mv}_a", "spice": f".meas dc {tag}_{mv}_a find i(vd{tag}) at={mv}m", "unit": "A"}
    for tag in ("n", "p") for mv in range(550, 2001, 50)
]
emit("threshold-binned", cal, {"kind": "dc", "args": "vsweep 0.55 2.00 0.05"}, N0, threshold,
     model_check=True, deck="gate-drive-binned")
emit("gate-cap-binned", None, {"kind": "ac", "args": "lin 1 1e6 1e6"}, N0,
     [expr(f"cg_{tag}_f_per_um", f"abs(imag(i(vg{tag})[0]))/(6.28318530718e6*100)")
      for tag in ("n", "p")], model_check=True, deck="gate-drive-binned")

# --- B.9: a separately biased well above the highest channel terminal.
# A 10 ohm feed and a 2 pF well capacitor exercise well motion; the source
# behind them is an explicit test supply. The diffusion geometry is a
# 0.5 um stripe at each end of each finger, not extracted layout data.
P_OUT = f"{P} {FINGER} m=40 ad=12.5 as=12.5 pd=51 ps=51"
N_IN = f"{N} {FINGER} m=60 ad=12.5 as=12.5 pd=51 ps=51"


def delivery_cards():
    cards = [".param vdrv=2.248 vwb=5.45", "vvin vin 0 3.30", "vout vout 0 5.0",
             "vwb wsrc 0 {vwb}", "rwell wsrc well 10", "cwell well 0 2p"]
    for i, t0 in ((1, 0.0), (2, TH)):
        cards += [
            f"va{i} a{i} 0 pulse(0 {{vdrv-0.438}} {t0 + 1:.4f}n 1n 1n {TH - 2:.4f}n {2 * TH:.4f}n)",
            f"vb{i} drv{i} a{i} pulse(0 0.438 {t0 + 3.5:.4f}n 1n 1n {TH - 4.5:.4f}n {2 * TH:.4f}n)",
            f"rd{i} drv{i} b{i} 10",
            f"vg{i} g{i} 0 pulse(5 0 {t0 + 2.5:.4f}n 0.5n 0.5n {TH - 4.0:.4f}n {2 * TH:.4f}n)",
            f"c{i} n{i} b{i} 500p", f"cbp{i} b{i} 0 10p", f"cfn{i} n{i} 0 5p",
            f"xp{i} n{i} g{i} vout well {P_OUT}", f"xn{i} n{i} n{3-i} vin 0 {N_IN}",
        ]
    cards += [
        ".ic v(n1)=3.2 v(n2)=3.2",
        "bpf pf 0 v=max(v(vout),max(v(n1),v(n2)))-v(well)",
        "bnf nf 0 v=-min(v(vin),min(v(n1),v(n2)))",
        "bpr pr 0 v=v(well)-min(v(vout),min(v(n1),v(n2)))",
        "bnr nr 0 v=max(v(vin),max(v(n1),v(n2)))",
        "bpox pox 0 v=max(max(abs(v(g1,vout)),abs(v(g1,n1))),max(abs(v(g2,vout)),abs(v(g2,n2))))",
        "bnox nox 0 v=max(abs(v(n1,n2)),max(abs(v(n1,vin)),abs(v(n2,vin))))",
        "bdsp dsp 0 v=max(abs(v(n1,vout)),abs(v(n2,vout)))",
        "bdsn dsn 0 v=max(abs(v(n1,vin)),abs(v(n2,vin)))",
        "biwb iwb 0 v=abs(i(vwb))",
    ]
    return cards


def peak(name, vector, limit=None):
    measurement = meas(name, f"max v({vector})")
    if limit is not None:
        measurement["limits"] = {"max": limit}
    return measurement


end = 16 * TH
start = 14 * TH
m = [meas("q_period_c", f"integ i(vout) from={start:.4f}n to={end:.4f}n"),
     meas("q_prev_period_c", f"integ i(vout) from={12 * TH:.4f}n to={start:.4f}n"),
     peak("pk_p_anode_minus_well_v", "pf", 0), peak("pk_n_anode_minus_body_v", "nf", 0),
     peak("pk_p_body_reverse_v", "pr", 5.5), peak("pk_n_body_reverse_v", "nr", 5.5),
     peak("pk_p_gate_v", "pox", 5.5), peak("pk_n_gate_v", "nox", 5.5),
     peak("pk_p_vds_v", "dsp", 10.5), peak("pk_n_vds_v", "dsn", 10.5),
     peak("pk_abs_well_current_a", "iwb"),
     meas("pk_well_substrate_v", "max v(well)"),
     meas("min_well_substrate_v", "min v(well)")]
analysis = {"kind": "tran", "args": f"5p {end:.4f}n 0 5p"}
emit("well-delivery-n0", delivery_cards(), analysis, N0, m, {"vwb": [5.0, 5.45]},
     model_check=True, deck="well-delivery")
# At 3.63 V, 2.12 V is the driver rail at D3's 0.75 V transfer cap for VOUT=5 V.
emit("well-delivery-highline", None, analysis, point("tt", 27, 3.63), m,
     {"vdrv": [2.12, 2.12], "vwb": [5.0, 5.45]}, model_check=True, deck="well-delivery")
emit("well-delivery-cold", None, analysis,
     {"process": ["sf", "ff"], "temperature_c": [-40], "supply_v": {"vvin": [3.63]}}, m,
     {"vdrv": [2.12], "vwb": [5.45]}, model_check=True, deck="well-delivery")

emit("well-precharge", [
    "vvin vin 0 3.3", "vwb wsrc 0 5.45", "rwell wsrc well 10", "cwell well 0 2p",
    "vout vout 0 pwl(0 0 20u 5.2)",
    "bg gate 0 v=max(v(vin),v(vout))*(1-min(1,max(0,10*(v(vin)-v(vout)-0.1))))",
    f"xpre vout gate vin well {P_OUT}",
    "bf f 0 v=max(v(vout),v(vin))-v(well)",
    "br r 0 v=v(well)-min(v(vout),v(vin))",
    "box ox 0 v=max(abs(v(gate,vin)),abs(v(gate,vout)))",
    "bds ds 0 v=abs(v(vin,vout))", "biwb iwb 0 v=abs(i(vwb))",
], {"kind": "tran", "args": "2.5n 20u 0 2.5n"}, N0,
     [peak("pk_p_anode_minus_well_v", "f", 0), peak("pk_p_body_reverse_v", "r", 5.5),
      peak("pk_p_gate_v", "ox", 5.5), peak("pk_p_vds_v", "ds", 10.5),
      peak("pk_abs_well_current_a", "iwb"), meas("pk_well_substrate_v", "max v(well)"),
      meas("min_well_substrate_v", "min v(well)")], model_check=True)
