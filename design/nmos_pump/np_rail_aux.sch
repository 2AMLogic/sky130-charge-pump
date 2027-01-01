v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Auxiliary plate rail: sets the boosted gate level} 0 -220 0 0 0.65 0.65 {}
C {devices/iopin.sym} 0 -160 0 0 {name=p0 lab=vin}
C {devices/iopin.sym} 100 -160 0 0 {name=p1 lab=vss}
C {devices/iopin.sym} 200 -160 0 0 {name=p2 lab=en}
C {devices/iopin.sym} 300 -160 0 0 {name=p3 lab=enb}
C {devices/iopin.sym} 400 -160 0 0 {name=p4 lab=vref}
C {devices/iopin.sym} 500 -160 0 0 {name=p5 lab=ib}
C {devices/iopin.sym} 600 -160 0 0 {name=p6 lab=vhi}
C {devices/iopin.sym} 700 -160 0 0 {name=p7 lab=vlo}
C {devices/iopin.sym} 0 -130 0 0 {name=p8 lab=rail}
T {Sense: resistor-weighted sum of VIN and the rail against VREF} 0 -10 0 0 0.4 0.4 {}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 60 90 0 0 {name=sw W=25 L=0.5 nf=1 mult=2 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x2} 90 102 0 0 0.2 0.2 {}
N 80 120 80 135 {}
C {devices/lab_pin.sym} 80 135 0 0 {name=l1 lab=vsen}
N 40 90 15 90 {}
C {devices/lab_pin.sym} 15 90 0 0 {name=l2 lab=enb}
N 80 60 80 45 {}
C {devices/lab_pin.sym} 80 45 0 0 {name=l3 lab=vin}
N 80 90 115 90 {}
C {devices/lab_pin.sym} 115 90 0 1 {name=l4 lab=vin}
C {sky130_fd_pr/res_high_po.sym} 360 90 0 0 {name=r1 W=2 L=616 model=res_high_po spiceprefix=X mult=1}
N 360 60 360 45 {}
C {devices/lab_pin.sym} 360 45 0 0 {name=l5 lab=vsen}
N 360 120 360 135 {}
C {devices/lab_pin.sym} 360 135 0 0 {name=l6 lab=s}
N 340 90 315 90 {}
C {devices/lab_pin.sym} 315 90 0 0 {name=l7 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 660 90 0 0 {name=r2 W=2 L=616 model=res_high_po spiceprefix=X mult=1}
N 660 60 660 45 {}
C {devices/lab_pin.sym} 660 45 0 0 {name=l8 lab=rail}
N 660 120 660 135 {}
C {devices/lab_pin.sym} 660 135 0 0 {name=l9 lab=s}
N 640 90 615 90 {}
C {devices/lab_pin.sym} 615 90 0 0 {name=l10 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 960 90 0 0 {name=r3 W=2 L=216 model=res_high_po spiceprefix=X mult=1}
N 960 60 960 45 {}
C {devices/lab_pin.sym} 960 45 0 0 {name=l11 lab=s}
N 960 120 960 135 {}
C {devices/lab_pin.sym} 960 135 0 0 {name=l12 lab=vss}
N 940 90 915 90 {}
C {devices/lab_pin.sym} 915 90 0 0 {name=l13 lab=vss}
T {Current-mirror amplifier} 0 300 0 0 0.4 0.4 {}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 60 400 0 0 {name=tail W=32 L=2 nf=1 mult=1 ad=9.28 as=9.28 pd=64.58 ps=64.58 nrd=0.004375 nrs=0.004375 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {32/2 x1} 90 412 0 0 0.2 0.2 {}
N 80 430 80 445 {}
C {devices/lab_pin.sym} 80 445 0 0 {name=l14 lab=t}
N 40 400 15 400 {}
C {devices/lab_pin.sym} 15 400 0 0 {name=l15 lab=ib}
N 80 370 80 355 {}
C {devices/lab_pin.sym} 80 355 0 0 {name=l16 lab=vhi}
N 80 400 115 400 {}
C {devices/lab_pin.sym} 115 400 0 1 {name=l17 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 360 400 0 0 {name=ms W=20 L=1 nf=1 mult=1 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {20/1 x1} 390 412 0 0 0.2 0.2 {}
N 380 430 380 445 {}
C {devices/lab_pin.sym} 380 445 0 0 {name=l18 lab=d1}
N 340 400 315 400 {}
C {devices/lab_pin.sym} 315 400 0 0 {name=l19 lab=s}
N 380 370 380 355 {}
C {devices/lab_pin.sym} 380 355 0 0 {name=l20 lab=t}
N 380 400 415 400 {}
C {devices/lab_pin.sym} 415 400 0 1 {name=l21 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 660 400 0 0 {name=mr W=20 L=1 nf=1 mult=1 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {20/1 x1} 690 412 0 0 0.2 0.2 {}
N 680 430 680 445 {}
C {devices/lab_pin.sym} 680 445 0 0 {name=l22 lab=d2}
N 640 400 615 400 {}
C {devices/lab_pin.sym} 615 400 0 0 {name=l23 lab=vref}
N 680 370 680 355 {}
C {devices/lab_pin.sym} 680 355 0 0 {name=l24 lab=t}
N 680 400 715 400 {}
C {devices/lab_pin.sym} 715 400 0 1 {name=l25 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 960 400 0 0 {name=m3 W=4 L=1 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.035 nrs=0.035 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {4/1 x1} 990 412 0 0 0.2 0.2 {}
N 980 370 980 355 {}
C {devices/lab_pin.sym} 980 355 0 0 {name=l26 lab=d1}
N 940 400 915 400 {}
C {devices/lab_pin.sym} 915 400 0 0 {name=l27 lab=d1}
N 980 430 980 445 {}
C {devices/lab_pin.sym} 980 445 0 0 {name=l28 lab=vss}
N 980 400 1015 400 {}
C {devices/lab_pin.sym} 1015 400 0 1 {name=l29 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1260 400 0 0 {name=m4 W=4 L=1 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.035 nrs=0.035 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {4/1 x1} 1290 412 0 0 0.2 0.2 {}
N 1280 370 1280 355 {}
C {devices/lab_pin.sym} 1280 355 0 0 {name=l30 lab=d2}
N 1240 400 1215 400 {}
C {devices/lab_pin.sym} 1215 400 0 0 {name=l31 lab=d2}
N 1280 430 1280 445 {}
C {devices/lab_pin.sym} 1280 445 0 0 {name=l32 lab=vss}
N 1280 400 1315 400 {}
C {devices/lab_pin.sym} 1315 400 0 1 {name=l33 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 580 0 0 {name=m5 W=4 L=1 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.035 nrs=0.035 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {4/1 x1} 90 592 0 0 0.2 0.2 {}
N 80 550 80 535 {}
C {devices/lab_pin.sym} 80 535 0 0 {name=l34 lab=g}
N 40 580 15 580 {}
C {devices/lab_pin.sym} 15 580 0 0 {name=l35 lab=d1}
N 80 610 80 625 {}
C {devices/lab_pin.sym} 80 625 0 0 {name=l36 lab=vss}
N 80 580 115 580 {}
C {devices/lab_pin.sym} 115 580 0 1 {name=l37 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 360 580 0 0 {name=m6 W=4 L=1 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.035 nrs=0.035 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {4/1 x1} 390 592 0 0 0.2 0.2 {}
N 380 550 380 535 {}
C {devices/lab_pin.sym} 380 535 0 0 {name=l38 lab=g7}
N 340 580 315 580 {}
C {devices/lab_pin.sym} 315 580 0 0 {name=l39 lab=d2}
N 380 610 380 625 {}
C {devices/lab_pin.sym} 380 625 0 0 {name=l40 lab=vss}
N 380 580 415 580 {}
C {devices/lab_pin.sym} 415 580 0 1 {name=l41 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 660 580 0 0 {name=m7 W=8 L=1 nf=1 mult=1 ad=2.32 as=2.32 pd=16.58 ps=16.58 nrd=0.0175 nrs=0.0175 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {8/1 x1} 690 592 0 0 0.2 0.2 {}
N 680 610 680 625 {}
C {devices/lab_pin.sym} 680 625 0 0 {name=l42 lab=g7}
N 640 580 615 580 {}
C {devices/lab_pin.sym} 615 580 0 0 {name=l43 lab=g7}
N 680 550 680 535 {}
C {devices/lab_pin.sym} 680 535 0 0 {name=l44 lab=vin}
N 680 580 715 580 {}
C {devices/lab_pin.sym} 715 580 0 1 {name=l45 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 960 580 0 0 {name=m8 W=8 L=1 nf=1 mult=1 ad=2.32 as=2.32 pd=16.58 ps=16.58 nrd=0.0175 nrs=0.0175 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {8/1 x1} 990 592 0 0 0.2 0.2 {}
N 980 610 980 625 {}
C {devices/lab_pin.sym} 980 625 0 0 {name=l46 lab=g}
N 940 580 915 580 {}
C {devices/lab_pin.sym} 915 580 0 0 {name=l47 lab=g7}
N 980 550 980 535 {}
C {devices/lab_pin.sym} 980 535 0 0 {name=l48 lab=vin}
N 980 580 1015 580 {}
C {devices/lab_pin.sym} 1015 580 0 1 {name=l49 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1260 580 0 0 {name=cd1 model=cap_mim_m3_1 W=10 L=10 MF=1 spiceprefix=X}
N 1260 550 1260 535 {}
C {devices/lab_pin.sym} 1260 535 0 0 {name=l50 lab=d1}
N 1260 610 1260 625 {}
C {devices/lab_pin.sym} 1260 625 0 0 {name=l51 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 60 760 0 0 {name=cd2 model=cap_mim_m3_1 W=10 L=10 MF=1 spiceprefix=X}
N 60 730 60 715 {}
C {devices/lab_pin.sym} 60 715 0 0 {name=l52 lab=d2}
N 60 790 60 805 {}
C {devices/lab_pin.sym} 60 805 0 0 {name=l53 lab=vss}
T {Pass device, off-state pull-up with rest offset, compensation, minimum load} 0 970 0 0 0.4 0.4 {}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 60 1070 0 0 {name=pass W=25 L=0.5 nf=1 mult=8 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x8} 90 1082 0 0 0.2 0.2 {}
N 80 1100 80 1115 {}
C {devices/lab_pin.sym} 80 1115 0 0 {name=l54 lab=rail}
N 40 1070 15 1070 {}
C {devices/lab_pin.sym} 15 1070 0 0 {name=l55 lab=g}
N 80 1040 80 1025 {}
C {devices/lab_pin.sym} 80 1025 0 0 {name=l56 lab=vin}
N 80 1070 115 1070 {}
C {devices/lab_pin.sym} 115 1070 0 1 {name=l57 lab=vin}
C {sky130_fd_pr/res_high_po.sym} 360 1070 0 0 {name=rg W=2 L=4000 model=res_high_po spiceprefix=X mult=1}
N 360 1040 360 1025 {}
C {devices/lab_pin.sym} 360 1025 0 0 {name=l58 lab=vin}
N 360 1100 360 1115 {}
C {devices/lab_pin.sym} 360 1115 0 0 {name=l59 lab=g}
N 340 1070 315 1070 {}
C {devices/lab_pin.sym} 315 1070 0 0 {name=l60 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 660 1070 0 0 {name=rst1 W=2 L=20 nf=1 mult=1 ad=0.58 as=0.58 pd=4.58 ps=4.58 nrd=0.07 nrs=0.07 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {2/20 x1} 690 1082 0 0 0.2 0.2 {}
N 680 1040 680 1025 {}
C {devices/lab_pin.sym} 680 1025 0 0 {name=l61 lab=g}
N 640 1070 615 1070 {}
C {devices/lab_pin.sym} 615 1070 0 0 {name=l62 lab=vref}
N 680 1100 680 1115 {}
C {devices/lab_pin.sym} 680 1115 0 0 {name=l63 lab=rx}
N 680 1070 715 1070 {}
C {devices/lab_pin.sym} 715 1070 0 1 {name=l64 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 960 1070 0 0 {name=rst2 W=2 L=20 nf=1 mult=1 ad=0.58 as=0.58 pd=4.58 ps=4.58 nrd=0.07 nrs=0.07 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {2/20 x1} 990 1082 0 0 0.2 0.2 {}
N 980 1040 980 1025 {}
C {devices/lab_pin.sym} 980 1025 0 0 {name=l65 lab=rx}
N 940 1070 915 1070 {}
C {devices/lab_pin.sym} 915 1070 0 0 {name=l66 lab=vref}
N 980 1100 980 1115 {}
C {devices/lab_pin.sym} 980 1115 0 0 {name=l67 lab=vlo}
N 980 1070 1015 1070 {}
C {devices/lab_pin.sym} 1015 1070 0 1 {name=l68 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 1260 1070 0 0 {name=rz W=2 L=62 model=res_high_po spiceprefix=X mult=1}
N 1260 1040 1260 1025 {}
C {devices/lab_pin.sym} 1260 1025 0 0 {name=l69 lab=g}
N 1260 1100 1260 1115 {}
C {devices/lab_pin.sym} 1260 1115 0 0 {name=l70 lab=z}
N 1240 1070 1215 1070 {}
C {devices/lab_pin.sym} 1215 1070 0 0 {name=l71 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 60 1250 0 0 {name=cc model=cap_mim_m3_1 W=50 L=50 MF=2 spiceprefix=X}
N 60 1220 60 1205 {}
C {devices/lab_pin.sym} 60 1205 0 0 {name=l72 lab=z}
N 60 1280 60 1295 {}
C {devices/lab_pin.sym} 60 1295 0 0 {name=l73 lab=rail}
C {sky130_fd_pr/cap_mim_m3_1.sym} 360 1250 0 0 {name=cb model=cap_mim_m3_1 W=50 L=50 MF=20 spiceprefix=X}
N 360 1220 360 1205 {}
C {devices/lab_pin.sym} 360 1205 0 0 {name=l74 lab=rail}
N 360 1280 360 1295 {}
C {devices/lab_pin.sym} 360 1295 0 0 {name=l75 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 660 1250 0 0 {name=rb W=2 L=124 model=res_high_po spiceprefix=X mult=1}
N 660 1220 660 1205 {}
C {devices/lab_pin.sym} 660 1205 0 0 {name=l76 lab=rail}
N 660 1280 660 1295 {}
C {devices/lab_pin.sym} 660 1295 0 0 {name=l77 lab=vss}
N 640 1250 615 1250 {}
C {devices/lab_pin.sym} 615 1250 0 0 {name=l78 lab=vss}
T {EN-edge charge injection: every node at rest at a rail moves into its reverse-biased side first} 0 1460 0 0 0.4 0.4 {}
C {sky130_fd_pr/cap_mim_m3_1.sym} 60 1560 0 0 {name=ck model=cap_mim_m3_1 W=5 L=5 MF=1 spiceprefix=X}
N 60 1530 60 1515 {}
C {devices/lab_pin.sym} 60 1515 0 0 {name=l79 lab=g}
N 60 1590 60 1605 {}
C {devices/lab_pin.sym} 60 1605 0 0 {name=l80 lab=enb}
C {sky130_fd_pr/cap_mim_m3_1.sym} 360 1560 0 0 {name=j1 model=cap_mim_m3_1 W=2 L=2 MF=1 spiceprefix=X}
N 360 1530 360 1515 {}
C {devices/lab_pin.sym} 360 1515 0 0 {name=l81 lab=en}
N 360 1590 360 1605 {}
C {devices/lab_pin.sym} 360 1605 0 0 {name=l82 lab=d1}
C {sky130_fd_pr/cap_mim_m3_1.sym} 660 1560 0 0 {name=j2 model=cap_mim_m3_1 W=2 L=2 MF=1 spiceprefix=X}
N 660 1530 660 1515 {}
C {devices/lab_pin.sym} 660 1515 0 0 {name=l83 lab=en}
N 660 1590 660 1605 {}
C {devices/lab_pin.sym} 660 1605 0 0 {name=l84 lab=d2}
C {sky130_fd_pr/cap_mim_m3_1.sym} 960 1560 0 0 {name=jr model=cap_mim_m3_1 W=22 L=22 MF=1 spiceprefix=X}
N 960 1530 960 1515 {}
C {devices/lab_pin.sym} 960 1515 0 0 {name=l85 lab=en}
N 960 1590 960 1605 {}
C {devices/lab_pin.sym} 960 1605 0 0 {name=l86 lab=rail}
