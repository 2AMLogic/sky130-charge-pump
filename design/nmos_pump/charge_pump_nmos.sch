v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Regulated all-NMOS boost charge pump} 0 -220 0 0 0.65 0.65 {}
C {devices/iopin.sym} 0 -160 0 0 {name=p0 lab=VIN}
C {devices/iopin.sym} 100 -160 0 0 {name=p1 lab=VSS}
C {devices/iopin.sym} 200 -160 0 0 {name=p2 lab=VOUT}
C {devices/iopin.sym} 300 -160 0 0 {name=p3 lab=EN}
C {devices/iopin.sym} 400 -160 0 0 {name=p4 lab=VREF}
T {Control and supplies} 0 -10 0 0 0.4 0.4 {}
C {np_bias.sym} 180 180 0 0 {name=xbias}
N 40 60 10 60 {}
C {devices/lab_pin.sym} 10 60 0 0 {name=l1 lab=VIN}
N 40 90 10 90 {}
C {devices/lab_pin.sym} 10 90 0 0 {name=l2 lab=VSS}
N 40 120 10 120 {}
C {devices/lab_pin.sym} 10 120 0 0 {name=l3 lab=EN}
N 40 150 10 150 {}
C {devices/lab_pin.sym} 10 150 0 0 {name=l4 lab=enb}
N 320 60 350 60 {}
C {devices/lab_pin.sym} 350 60 0 1 {name=l5 lab=vhi}
N 320 90 350 90 {}
C {devices/lab_pin.sym} 350 90 0 1 {name=l6 lab=vlo}
N 320 120 350 120 {}
C {devices/lab_pin.sym} 350 120 0 1 {name=l7 lab=ib}
C {np_clock.sym} 660 180 0 0 {name=xclock}
N 520 60 490 60 {}
C {devices/lab_pin.sym} 490 60 0 0 {name=l8 lab=VIN}
N 520 90 490 90 {}
C {devices/lab_pin.sym} 490 90 0 0 {name=l9 lab=VSS}
N 520 120 490 120 {}
C {devices/lab_pin.sym} 490 120 0 0 {name=l10 lab=EN}
N 520 150 490 150 {}
C {devices/lab_pin.sym} 490 150 0 0 {name=l11 lab=vhi}
N 800 60 830 60 {}
C {devices/lab_pin.sym} 830 60 0 1 {name=l12 lab=vlo}
N 800 90 830 90 {}
C {devices/lab_pin.sym} 830 90 0 1 {name=l13 lab=m1}
N 800 120 830 120 {}
C {devices/lab_pin.sym} 830 120 0 1 {name=l14 lab=m2}
C {np_rail_main.sym} 1140 180 0 0 {name=xmain}
N 1000 60 970 60 {}
C {devices/lab_pin.sym} 970 60 0 0 {name=l15 lab=VIN}
N 1000 90 970 90 {}
C {devices/lab_pin.sym} 970 90 0 0 {name=l16 lab=VSS}
N 1000 120 970 120 {}
C {devices/lab_pin.sym} 970 120 0 0 {name=l17 lab=EN}
N 1000 150 970 150 {}
C {devices/lab_pin.sym} 970 150 0 0 {name=l18 lab=enb}
N 1000 180 970 180 {}
C {devices/lab_pin.sym} 970 180 0 0 {name=l19 lab=VREF}
N 1280 60 1310 60 {}
C {devices/lab_pin.sym} 1310 60 0 1 {name=l20 lab=ib}
N 1280 90 1310 90 {}
C {devices/lab_pin.sym} 1310 90 0 1 {name=l21 lab=vhi}
N 1280 120 1310 120 {}
C {devices/lab_pin.sym} 1310 120 0 1 {name=l22 lab=vlo}
N 1280 150 1310 150 {}
C {devices/lab_pin.sym} 1310 150 0 1 {name=l23 lab=vpr}
C {np_rail_aux.sym} 180 600 0 0 {name=xaux}
N 40 480 10 480 {}
C {devices/lab_pin.sym} 10 480 0 0 {name=l24 lab=VIN}
N 40 510 10 510 {}
C {devices/lab_pin.sym} 10 510 0 0 {name=l25 lab=VSS}
N 40 540 10 540 {}
C {devices/lab_pin.sym} 10 540 0 0 {name=l26 lab=EN}
N 40 570 10 570 {}
C {devices/lab_pin.sym} 10 570 0 0 {name=l27 lab=enb}
N 40 600 10 600 {}
C {devices/lab_pin.sym} 10 600 0 0 {name=l28 lab=VREF}
N 320 480 350 480 {}
C {devices/lab_pin.sym} 350 480 0 1 {name=l29 lab=ib}
N 320 510 350 510 {}
C {devices/lab_pin.sym} 350 510 0 1 {name=l30 lab=vhi}
N 320 540 350 540 {}
C {devices/lab_pin.sym} 350 540 0 1 {name=l31 lab=vlo}
N 320 570 350 570 {}
C {devices/lab_pin.sym} 350 570 0 1 {name=l32 lab=vx}
T {Power legs} 0 960 0 0 0.4 0.4 {}
C {np_leg.sym} 180 1150 0 0 {name=xleg1}
N 40 1030 10 1030 {}
C {devices/lab_pin.sym} 10 1030 0 0 {name=l33 lab=VIN}
N 40 1060 10 1060 {}
C {devices/lab_pin.sym} 10 1060 0 0 {name=l34 lab=VSS}
N 40 1090 10 1090 {}
C {devices/lab_pin.sym} 10 1090 0 0 {name=l35 lab=VOUT}
N 40 1120 10 1120 {}
C {devices/lab_pin.sym} 10 1120 0 0 {name=l36 lab=EN}
N 40 1150 10 1150 {}
C {devices/lab_pin.sym} 10 1150 0 0 {name=l37 lab=m1}
N 40 1180 10 1180 {}
C {devices/lab_pin.sym} 10 1180 0 0 {name=l38 lab=vhi}
N 40 1210 10 1210 {}
C {devices/lab_pin.sym} 10 1210 0 0 {name=l39 lab=vlo}
N 320 1030 350 1030 {}
C {devices/lab_pin.sym} 350 1030 0 1 {name=l40 lab=vpl}
N 320 1060 350 1060 {}
C {devices/lab_pin.sym} 350 1060 0 1 {name=l41 lab=vx}
N 320 1090 350 1090 {}
C {devices/lab_pin.sym} 350 1090 0 1 {name=l42 lab=gb}
N 320 1120 350 1120 {}
C {devices/lab_pin.sym} 350 1120 0 1 {name=l43 lab=gbx}
N 320 1150 350 1150 {}
C {devices/lab_pin.sym} 350 1150 0 1 {name=l44 lab=a2}
N 320 1180 350 1180 {}
C {devices/lab_pin.sym} 350 1180 0 1 {name=l45 lab=a1}
N 320 1210 350 1210 {}
C {devices/lab_pin.sym} 350 1210 0 1 {name=l94 lab=VREF}
C {np_leg.sym} 660 1150 0 0 {name=xleg2}
N 520 1030 490 1030 {}
C {devices/lab_pin.sym} 490 1030 0 0 {name=l46 lab=VIN}
N 520 1060 490 1060 {}
C {devices/lab_pin.sym} 490 1060 0 0 {name=l47 lab=VSS}
N 520 1090 490 1090 {}
C {devices/lab_pin.sym} 490 1090 0 0 {name=l48 lab=VOUT}
N 520 1120 490 1120 {}
C {devices/lab_pin.sym} 490 1120 0 0 {name=l49 lab=EN}
N 520 1150 490 1150 {}
C {devices/lab_pin.sym} 490 1150 0 0 {name=l50 lab=m2}
N 520 1180 490 1180 {}
C {devices/lab_pin.sym} 490 1180 0 0 {name=l51 lab=vhi}
N 520 1210 490 1210 {}
C {devices/lab_pin.sym} 490 1210 0 0 {name=l52 lab=vlo}
N 800 1030 830 1030 {}
C {devices/lab_pin.sym} 830 1030 0 1 {name=l53 lab=vpl}
N 800 1060 830 1060 {}
C {devices/lab_pin.sym} 830 1060 0 1 {name=l54 lab=vx}
N 800 1090 830 1090 {}
C {devices/lab_pin.sym} 830 1090 0 1 {name=l55 lab=gb}
N 800 1120 830 1120 {}
C {devices/lab_pin.sym} 830 1120 0 1 {name=l56 lab=gbx}
N 800 1150 830 1150 {}
C {devices/lab_pin.sym} 830 1150 0 1 {name=l57 lab=a1}
N 800 1180 830 1180 {}
C {devices/lab_pin.sym} 830 1180 0 1 {name=l58 lab=a2}
N 800 1210 830 1210 {}
C {devices/lab_pin.sym} 830 1210 0 1 {name=l95 lab=VREF}
T {Plate rail follower: vpl stays a threshold below gb until gb is up} 0 1510 0 0 0.4 0.4 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 1610 0 0 {name=ser W=25 L=0.5 nf=1 mult=60 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x60} 90 1622 0 0 0.2 0.2 {}
N 80 1580 80 1565 {}
C {devices/lab_pin.sym} 80 1565 0 0 {name=l59 lab=vpr}
N 40 1610 15 1610 {}
C {devices/lab_pin.sym} 15 1610 0 0 {name=l60 lab=serg}
N 80 1640 80 1655 {}
C {devices/lab_pin.sym} 80 1655 0 0 {name=l61 lab=vpl}
N 80 1610 115 1610 {}
C {devices/lab_pin.sym} 115 1610 0 1 {name=l62 lab=VSS}
C {sky130_fd_pr/res_high_po.sym} 360 1610 0 0 {name=rser W=2 L=308 model=res_high_po spiceprefix=X mult=1}
N 360 1580 360 1565 {}
C {devices/lab_pin.sym} 360 1565 0 0 {name=l63 lab=gb}
N 360 1640 360 1655 {}
C {devices/lab_pin.sym} 360 1655 0 0 {name=l64 lab=serg}
N 340 1610 315 1610 {}
C {devices/lab_pin.sym} 315 1610 0 0 {name=l65 lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 660 1610 0 0 {name=cvpl model=cap_mim_m3_1 W=50 L=50 MF=32 spiceprefix=X}
N 660 1580 660 1565 {}
C {devices/lab_pin.sym} 660 1565 0 0 {name=l66 lab=vpl}
N 660 1640 660 1655 {}
C {devices/lab_pin.sym} 660 1655 0 0 {name=l67 lab=VSS}
C {sky130_fd_pr/res_high_po.sym} 960 1610 0 0 {name=rvpl W=2 L=616 model=res_high_po spiceprefix=X mult=1}
N 960 1580 960 1565 {}
C {devices/lab_pin.sym} 960 1565 0 0 {name=l68 lab=vpl}
N 960 1640 960 1655 {}
C {devices/lab_pin.sym} 960 1655 0 0 {name=l69 lab=VSS}
N 940 1610 915 1610 {}
C {devices/lab_pin.sym} 915 1610 0 0 {name=l70 lab=VSS}
T {Gate bias reservoir: seeded from VOUT while EN is high, emptied while EN is low; output precharge and on-die capacitance} 0 1820 0 0 0.4 0.4 {}
C {sky130_fd_pr/res_high_po.sym} 60 1920 0 0 {name=rgb W=2 L=62 model=res_high_po spiceprefix=X mult=1}
N 60 1890 60 1875 {}
C {devices/lab_pin.sym} 60 1875 0 0 {name=l71 lab=gbx}
N 60 1950 60 1965 {}
C {devices/lab_pin.sym} 60 1965 0 0 {name=l72 lab=gb}
N 40 1920 15 1920 {}
C {devices/lab_pin.sym} 15 1920 0 0 {name=l73 lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 360 1920 0 0 {name=cgb model=cap_mim_m3_1 W=50 L=50 MF=2 spiceprefix=X}
N 360 1890 360 1875 {}
C {devices/lab_pin.sym} 360 1875 0 0 {name=l74 lab=gb}
N 360 1950 360 1965 {}
C {devices/lab_pin.sym} 360 1965 0 0 {name=l75 lab=VSS}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 660 1920 0 0 {name=gbd W=2 L=0.5 nf=1 mult=1 ad=0.58 as=0.58 pd=4.58 ps=4.58 nrd=0.07 nrs=0.07 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {2/0.5 x1} 690 1932 0 0 0.2 0.2 {}
N 680 1890 680 1875 {}
C {devices/lab_pin.sym} 680 1875 0 0 {name=l76 lab=VOUT}
N 640 1920 615 1920 {}
C {devices/lab_pin.sym} 615 1920 0 0 {name=l77 lab=EN}
N 680 1950 680 1965 {}
C {devices/lab_pin.sym} 680 1965 0 0 {name=l78 lab=gb}
N 680 1920 715 1920 {}
C {devices/lab_pin.sym} 715 1920 0 1 {name=l79 lab=VSS}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 960 1920 0 0 {name=gbp W=1 L=20 nf=1 mult=1 ad=0.29 as=0.29 pd=2.58 ps=2.58 nrd=0.14 nrs=0.14 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {1/20 x1} 990 1932 0 0 0.2 0.2 {}
N 980 1890 980 1875 {}
C {devices/lab_pin.sym} 980 1875 0 0 {name=l80 lab=gb}
N 940 1920 915 1920 {}
C {devices/lab_pin.sym} 915 1920 0 0 {name=l81 lab=enb}
N 980 1950 980 1965 {}
C {devices/lab_pin.sym} 980 1965 0 0 {name=l82 lab=vlo}
N 980 1920 1015 1920 {}
C {devices/lab_pin.sym} 1015 1920 0 1 {name=l83 lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1260 1920 0 0 {name=jgb model=cap_mim_m3_1 W=6 L=6 MF=1 spiceprefix=X}
N 1260 1890 1260 1875 {}
C {devices/lab_pin.sym} 1260 1875 0 0 {name=l84 lab=EN}
N 1260 1950 1260 1965 {}
C {devices/lab_pin.sym} 1260 1965 0 0 {name=l85 lab=gb}
C {sky130_fd_pr/cap_mim_m3_1.sym} 60 2100 0 0 {name=jlo model=cap_mim_m3_1 W=8 L=8 MF=1 spiceprefix=X}
N 60 2070 60 2055 {}
C {devices/lab_pin.sym} 60 2055 0 0 {name=l86 lab=EN}
N 60 2130 60 2145 {}
C {devices/lab_pin.sym} 60 2145 0 0 {name=l87 lab=vlo}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 360 2100 0 0 {name=pre W=20 L=0.5 nf=1 mult=6 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {20/0.5 x6} 390 2112 0 0 0.2 0.2 {}
N 380 2070 380 2055 {}
C {devices/lab_pin.sym} 380 2055 0 0 {name=l88 lab=VIN}
N 340 2100 315 2100 {}
C {devices/lab_pin.sym} 315 2100 0 0 {name=l89 lab=EN}
N 380 2130 380 2145 {}
C {devices/lab_pin.sym} 380 2145 0 0 {name=l90 lab=VOUT}
N 380 2100 415 2100 {}
C {devices/lab_pin.sym} 415 2100 0 1 {name=l91 lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 660 2100 0 0 {name=cout model=cap_mim_m3_1 W=49.85 L=49.85 MF=20 spiceprefix=X}
N 660 2070 660 2055 {}
C {devices/lab_pin.sym} 660 2055 0 0 {name=l92 lab=VOUT}
N 660 2130 660 2145 {}
C {devices/lab_pin.sym} 660 2145 0 0 {name=l93 lab=VSS}
