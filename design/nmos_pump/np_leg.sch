v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {One pump leg: auxiliary bank, boosted gates and main bank} 0 -220 0 0 0.65 0.65 {}
C {devices/iopin.sym} 0 -160 0 0 {name=p0 lab=vin}
C {devices/iopin.sym} 100 -160 0 0 {name=p1 lab=vss}
C {devices/iopin.sym} 200 -160 0 0 {name=p2 lab=vout}
C {devices/iopin.sym} 300 -160 0 0 {name=p3 lab=en}
C {devices/iopin.sym} 400 -160 0 0 {name=p4 lab=m}
C {devices/iopin.sym} 500 -160 0 0 {name=p5 lab=vhi}
C {devices/iopin.sym} 600 -160 0 0 {name=p6 lab=vlo}
C {devices/iopin.sym} 700 -160 0 0 {name=p7 lab=vpl}
C {devices/iopin.sym} 0 -130 0 0 {name=p8 lab=vx}
C {devices/iopin.sym} 100 -130 0 0 {name=p9 lab=gb}
C {devices/iopin.sym} 200 -130 0 0 {name=p10 lab=gbx}
C {devices/iopin.sym} 300 -130 0 0 {name=p11 lab=aop}
C {devices/iopin.sym} 400 -130 0 0 {name=p12 lab=a}
C {devices/iopin.sym} 500 -130 0 0 {name=p13 lab=vref}
T {Skewed drivers: plate pull-down gp falls first and rises last} 0 -10 0 0 0.4 0.4 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 90 0 0 {name=gp_n W=20 L=0.5 nf=1 mult=1 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {20/0.5 x1} 90 102 0 0 0.2 0.2 {}
N 80 60 80 45 {}
C {devices/lab_pin.sym} 80 45 0 0 {name=l1 lab=gp}
N 40 90 15 90 {}
C {devices/lab_pin.sym} 15 90 0 0 {name=l2 lab=m}
N 80 120 80 135 {}
C {devices/lab_pin.sym} 80 135 0 0 {name=l3 lab=vlo}
N 80 90 115 90 {}
C {devices/lab_pin.sym} 115 90 0 1 {name=l4 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 360 90 0 0 {name=gp_p W=6 L=0.5 nf=1 mult=1 ad=1.74 as=1.74 pd=12.58 ps=12.58 nrd=0.023333 nrs=0.023333 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {6/0.5 x1} 390 102 0 0 0.2 0.2 {}
N 380 120 380 135 {}
C {devices/lab_pin.sym} 380 135 0 0 {name=l5 lab=gp}
N 340 90 315 90 {}
C {devices/lab_pin.sym} 315 90 0 0 {name=l6 lab=m}
N 380 60 380 45 {}
C {devices/lab_pin.sym} 380 45 0 0 {name=l7 lab=vhi}
N 380 90 415 90 {}
C {devices/lab_pin.sym} 415 90 0 1 {name=l8 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 660 90 0 0 {name=gn_n W=1 L=0.5 nf=1 mult=1 ad=0.29 as=0.29 pd=2.58 ps=2.58 nrd=0.14 nrs=0.14 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {1/0.5 x1} 690 102 0 0 0.2 0.2 {}
N 680 60 680 45 {}
C {devices/lab_pin.sym} 680 45 0 0 {name=l9 lab=gn}
N 640 90 615 90 {}
C {devices/lab_pin.sym} 615 90 0 0 {name=l10 lab=m}
N 680 120 680 135 {}
C {devices/lab_pin.sym} 680 135 0 0 {name=l11 lab=vlo}
N 680 90 715 90 {}
C {devices/lab_pin.sym} 715 90 0 1 {name=l12 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 960 90 0 0 {name=gn_p W=20 L=0.5 nf=1 mult=1 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {20/0.5 x1} 990 102 0 0 0.2 0.2 {}
N 980 120 980 135 {}
C {devices/lab_pin.sym} 980 135 0 0 {name=l13 lab=gn}
N 940 90 915 90 {}
C {devices/lab_pin.sym} 915 90 0 0 {name=l14 lab=m}
N 980 60 980 45 {}
C {devices/lab_pin.sym} 980 45 0 0 {name=l15 lab=vhi}
N 980 90 1015 90 {}
C {devices/lab_pin.sym} 1015 90 0 1 {name=l16 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1260 90 0 0 {name=jgn model=cap_mim_m3_1 W=3 L=3 MF=1 spiceprefix=X}
N 1260 60 1260 45 {}
C {devices/lab_pin.sym} 1260 45 0 0 {name=l17 lab=vhi}
N 1260 120 1260 135 {}
C {devices/lab_pin.sym} 1260 135 0 0 {name=l18 lab=gn}
C {sky130_fd_pr/cap_mim_m3_1.sym} 60 270 0 0 {name=ja model=cap_mim_m3_1 W=5 L=5 MF=1 spiceprefix=X}
N 60 240 60 225 {}
C {devices/lab_pin.sym} 60 225 0 0 {name=l19 lab=en}
N 60 300 60 315 {}
C {devices/lab_pin.sym} 60 315 0 0 {name=l20 lab=a}
C {sky130_fd_pr/cap_mim_m3_1.sym} 360 270 0 0 {name=jp model=cap_mim_m3_1 W=16 L=16 MF=1 spiceprefix=X}
N 360 240 360 225 {}
C {devices/lab_pin.sym} 360 225 0 0 {name=l103 lab=vhi}
N 360 300 360 315 {}
C {devices/lab_pin.sym} 360 315 0 0 {name=l104 lab=p}
T {Auxiliary bank: a swings between VIN and the boosted level} 0 480 0 0 0.4 0.4 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 580 0 0 {name=ain W=25 L=0.5 nf=1 mult=4 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x4} 90 592 0 0 0.2 0.2 {}
N 80 550 80 535 {}
C {devices/lab_pin.sym} 80 535 0 0 {name=l21 lab=vin}
N 40 580 15 580 {}
C {devices/lab_pin.sym} 15 580 0 0 {name=l22 lab=aop}
N 80 610 80 625 {}
C {devices/lab_pin.sym} 80 625 0 0 {name=l23 lab=a}
N 80 580 115 580 {}
C {devices/lab_pin.sym} 115 580 0 1 {name=l24 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 360 580 0 0 {name=apre W=20 L=0.5 nf=1 mult=1 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {20/0.5 x1} 390 592 0 0 0.2 0.2 {}
N 380 550 380 535 {}
C {devices/lab_pin.sym} 380 535 0 0 {name=l25 lab=vin}
N 340 580 315 580 {}
C {devices/lab_pin.sym} 315 580 0 0 {name=l26 lab=en}
N 380 610 380 625 {}
C {devices/lab_pin.sym} 380 625 0 0 {name=l27 lab=a}
N 380 580 415 580 {}
C {devices/lab_pin.sym} 415 580 0 1 {name=l28 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 660 580 0 0 {name=ax model=cap_mim_m3_1 W=50 L=50 MF=12 spiceprefix=X}
N 660 550 660 535 {}
C {devices/lab_pin.sym} 660 535 0 0 {name=l29 lab=a}
N 660 610 660 625 {}
C {devices/lab_pin.sym} 660 625 0 0 {name=l30 lab=q}
C {devices/capa.sym} 960 580 0 0 {name=cax_bottom m=1 value=0.48276p}
N 960 550 960 535 {}
C {devices/lab_pin.sym} 960 535 0 0 {name=l31 lab=q}
N 960 610 960 625 {}
C {devices/lab_pin.sym} 960 625 0 0 {name=l32 lab=vss}
C {devices/capa.sym} 1260 580 0 0 {name=cax_top m=1 value=0.6p}
N 1260 550 1260 535 {}
C {devices/lab_pin.sym} 1260 535 0 0 {name=l33 lab=a}
N 1260 610 1260 625 {}
C {devices/lab_pin.sym} 1260 625 0 0 {name=l34 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 760 0 0 {name=qup W=25 L=0.5 nf=1 mult=4 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x4} 90 772 0 0 0.2 0.2 {}
N 80 730 80 715 {}
C {devices/lab_pin.sym} 80 715 0 0 {name=l35 lab=vx}
N 40 760 15 760 {}
C {devices/lab_pin.sym} 15 760 0 0 {name=l36 lab=b}
N 80 790 80 805 {}
C {devices/lab_pin.sym} 80 805 0 0 {name=l37 lab=q}
N 80 760 115 760 {}
C {devices/lab_pin.sym} 115 760 0 1 {name=l38 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 360 760 0 0 {name=qup2 W=40 L=0.5 nf=1 mult=1 ad=11.6 as=11.6 pd=80.58 ps=80.58 nrd=0.0035 nrs=0.0035 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {40/0.5 x1} 390 772 0 0 0.2 0.2 {}
N 380 730 380 715 {}
C {devices/lab_pin.sym} 380 715 0 0 {name=l39 lab=vx}
N 340 760 315 760 {}
C {devices/lab_pin.sym} 315 760 0 0 {name=l40 lab=m}
N 380 790 380 805 {}
C {devices/lab_pin.sym} 380 805 0 0 {name=l41 lab=q}
N 380 760 415 760 {}
C {devices/lab_pin.sym} 415 760 0 1 {name=l42 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 660 760 0 0 {name=qdn W=20 L=0.5 nf=1 mult=3 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {20/0.5 x3} 690 772 0 0 0.2 0.2 {}
N 680 730 680 715 {}
C {devices/lab_pin.sym} 680 715 0 0 {name=l43 lab=q}
N 640 760 615 760 {}
C {devices/lab_pin.sym} 615 760 0 0 {name=l44 lab=gp}
N 680 790 680 805 {}
C {devices/lab_pin.sym} 680 805 0 0 {name=l45 lab=vss}
N 680 760 715 760 {}
C {devices/lab_pin.sym} 715 760 0 1 {name=l46 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 960 760 0 0 {name=tq W=2 L=246 model=res_high_po spiceprefix=X mult=1}
N 960 730 960 715 {}
C {devices/lab_pin.sym} 960 715 0 0 {name=l47 lab=vhi}
N 960 790 960 805 {}
C {devices/lab_pin.sym} 960 805 0 0 {name=l48 lab=q}
N 940 760 915 760 {}
C {devices/lab_pin.sym} 915 760 0 0 {name=l49 lab=vss}
T {Level shifter: seed biases the source and well aw above b with a discharged} 0 970 0 0 0.4 0.4 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 1070 0 0 {name=bn W=25 L=0.5 nf=1 mult=2 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x2} 90 1082 0 0 0.2 0.2 {}
N 80 1040 80 1025 {}
C {devices/lab_pin.sym} 80 1025 0 0 {name=l50 lab=b}
N 40 1070 15 1070 {}
C {devices/lab_pin.sym} 15 1070 0 0 {name=l51 lab=gn}
N 80 1100 80 1115 {}
C {devices/lab_pin.sym} 80 1115 0 0 {name=l52 lab=vlo}
N 80 1070 115 1070 {}
C {devices/lab_pin.sym} 115 1070 0 1 {name=l53 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 360 1070 0 0 {name=bp W=20 L=0.5 nf=1 mult=2 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {20/0.5 x2} 390 1082 0 0 0.2 0.2 {}
N 380 1100 380 1115 {}
C {devices/lab_pin.sym} 380 1115 0 0 {name=l54 lab=b}
N 340 1070 315 1070 {}
C {devices/lab_pin.sym} 315 1070 0 0 {name=l55 lab=gn}
N 380 1040 380 1025 {}
C {devices/lab_pin.sym} 380 1025 0 0 {name=l56 lab=aw}
N 380 1070 415 1070 {}
C {devices/lab_pin.sym} 415 1070 0 1 {name=l57 lab=aw}
C {sky130_fd_pr/res_high_po.sym} 660 1070 0 0 {name=rtr W=2 L=154 model=res_high_po spiceprefix=X mult=1}
N 660 1040 660 1025 {}
C {devices/lab_pin.sym} 660 1025 0 0 {name=l58 lab=b}
N 660 1100 660 1115 {}
C {devices/lab_pin.sym} 660 1115 0 0 {name=l59 lab=vss}
N 640 1070 615 1070 {}
C {devices/lab_pin.sym} 615 1070 0 0 {name=l60 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 960 1070 0 0 {name=rwell W=2 L=2 model=res_high_po spiceprefix=X mult=48}
N 960 1040 960 1025 {}
C {devices/lab_pin.sym} 960 1025 0 0 {name=l103 lab=a}
N 960 1100 960 1115 {}
C {devices/lab_pin.sym} 960 1115 0 0 {name=l104 lab=aw}
N 940 1070 915 1070 {}
C {devices/lab_pin.sym} 915 1070 0 0 {name=l105 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1260 1070 0 0 {name=seed W=2 L=0.5 nf=1 mult=1 ad=0.58 as=0.58 pd=4.58 ps=4.58 nrd=0.07 nrs=0.07 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {2/0.5 x1} 1290 1082 0 0 0.2 0.2 {}
N 1280 1040 1280 1025 {}
C {devices/lab_pin.sym} 1280 1025 0 0 {name=l106 lab=vin}
N 1240 1070 1215 1070 {}
C {devices/lab_pin.sym} 1215 1070 0 0 {name=l107 lab=vref}
N 1280 1100 1280 1115 {}
C {devices/lab_pin.sym} 1280 1115 0 0 {name=l108 lab=aw}
N 1280 1070 1315 1070 {}
C {devices/lab_pin.sym} 1315 1070 0 1 {name=l109 lab=vss}
T {Main bank} 0 1280 0 0 0.4 0.4 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 1380 0 0 {name=in W=25 L=0.5 nf=1 mult=80 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x80} 90 1392 0 0 0.2 0.2 {}
N 80 1350 80 1335 {}
C {devices/lab_pin.sym} 80 1335 0 0 {name=l61 lab=vin}
N 40 1380 15 1380 {}
C {devices/lab_pin.sym} 15 1380 0 0 {name=l62 lab=aop}
N 80 1410 80 1425 {}
C {devices/lab_pin.sym} 80 1425 0 0 {name=l63 lab=f}
N 80 1380 115 1380 {}
C {devices/lab_pin.sym} 115 1380 0 1 {name=l64 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 360 1380 0 0 {name=fly model=cap_mim_m3_1 W=50 L=50 MF=90 spiceprefix=X}
N 360 1350 360 1335 {}
C {devices/lab_pin.sym} 360 1335 0 0 {name=l65 lab=f}
N 360 1410 360 1425 {}
C {devices/lab_pin.sym} 360 1425 0 0 {name=l66 lab=p}
C {devices/capa.sym} 660 1380 0 0 {name=cfly_bottom m=1 value=3.6207p}
N 660 1350 660 1335 {}
C {devices/lab_pin.sym} 660 1335 0 0 {name=l67 lab=p}
N 660 1410 660 1425 {}
C {devices/lab_pin.sym} 660 1425 0 0 {name=l68 lab=vss}
C {devices/capa.sym} 960 1380 0 0 {name=cfly_top m=1 value=4.5p}
N 960 1350 960 1335 {}
C {devices/lab_pin.sym} 960 1335 0 0 {name=l69 lab=f}
N 960 1410 960 1425 {}
C {devices/lab_pin.sym} 960 1425 0 0 {name=l70 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1260 1380 0 0 {name=pup W=25 L=0.5 nf=1 mult=24 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x24} 1290 1392 0 0 0.2 0.2 {}
N 1280 1350 1280 1335 {}
C {devices/lab_pin.sym} 1280 1335 0 0 {name=l71 lab=vpl}
N 1240 1380 1215 1380 {}
C {devices/lab_pin.sym} 1215 1380 0 0 {name=l72 lab=b}
N 1280 1410 1280 1425 {}
C {devices/lab_pin.sym} 1280 1425 0 0 {name=l73 lab=p}
N 1280 1380 1315 1380 {}
C {devices/lab_pin.sym} 1315 1380 0 1 {name=l74 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 1560 0 0 {name=pup2 W=25 L=0.5 nf=1 mult=2 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x2} 90 1572 0 0 0.2 0.2 {}
N 80 1530 80 1515 {}
C {devices/lab_pin.sym} 80 1515 0 0 {name=l75 lab=vpl}
N 40 1560 15 1560 {}
C {devices/lab_pin.sym} 15 1560 0 0 {name=l76 lab=m}
N 80 1590 80 1605 {}
C {devices/lab_pin.sym} 80 1605 0 0 {name=l77 lab=p}
N 80 1560 115 1560 {}
C {devices/lab_pin.sym} 115 1560 0 1 {name=l78 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 360 1560 0 0 {name=pdn W=25 L=0.5 nf=1 mult=20 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x20} 390 1572 0 0 0.2 0.2 {}
N 380 1530 380 1515 {}
C {devices/lab_pin.sym} 380 1515 0 0 {name=l79 lab=p}
N 340 1560 315 1560 {}
C {devices/lab_pin.sym} 315 1560 0 0 {name=l80 lab=gp}
N 380 1590 380 1605 {}
C {devices/lab_pin.sym} 380 1605 0 0 {name=l81 lab=vss}
N 380 1560 415 1560 {}
C {devices/lab_pin.sym} 415 1560 0 1 {name=l82 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 660 1560 0 0 {name=tp W=2 L=123 model=res_high_po spiceprefix=X mult=1}
N 660 1530 660 1515 {}
C {devices/lab_pin.sym} 660 1515 0 0 {name=l83 lab=vhi}
N 660 1590 660 1605 {}
C {devices/lab_pin.sym} 660 1605 0 0 {name=l84 lab=p}
N 640 1560 615 1560 {}
C {devices/lab_pin.sym} 615 1560 0 0 {name=l85 lab=vss}
T {Output switch: gate coupled from b, centred on gb by a resistor} 0 1770 0 0 0.4 0.4 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 1870 0 0 {name=out W=25 L=0.5 nf=1 mult=80 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x80} 90 1882 0 0 0.2 0.2 {}
N 80 1840 80 1825 {}
C {devices/lab_pin.sym} 80 1825 0 0 {name=l86 lab=f}
N 40 1870 15 1870 {}
C {devices/lab_pin.sym} 15 1870 0 0 {name=l87 lab=go}
N 80 1900 80 1915 {}
C {devices/lab_pin.sym} 80 1915 0 0 {name=l88 lab=vout}
N 80 1870 115 1870 {}
C {devices/lab_pin.sym} 115 1870 0 1 {name=l89 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 360 1870 0 0 {name=cg model=cap_mim_m3_1 W=50 L=50 MF=4 spiceprefix=X}
N 360 1840 360 1825 {}
C {devices/lab_pin.sym} 360 1825 0 0 {name=l90 lab=go}
N 360 1900 360 1915 {}
C {devices/lab_pin.sym} 360 1915 0 0 {name=l91 lab=b}
C {devices/capa.sym} 660 1870 0 0 {name=ccg_bottom m=1 value=0.16092p}
N 660 1840 660 1825 {}
C {devices/lab_pin.sym} 660 1825 0 0 {name=l92 lab=b}
N 660 1900 660 1915 {}
C {devices/lab_pin.sym} 660 1915 0 0 {name=l93 lab=vss}
C {devices/capa.sym} 960 1870 0 0 {name=ccg_top m=1 value=0.2p}
N 960 1840 960 1825 {}
C {devices/lab_pin.sym} 960 1825 0 0 {name=l94 lab=go}
N 960 1900 960 1915 {}
C {devices/lab_pin.sym} 960 1915 0 0 {name=l95 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 1260 1870 0 0 {name=rg W=2 L=123 model=res_high_po spiceprefix=X mult=1}
N 1260 1840 1260 1825 {}
C {devices/lab_pin.sym} 1260 1825 0 0 {name=l96 lab=go}
N 1260 1900 1260 1915 {}
C {devices/lab_pin.sym} 1260 1915 0 0 {name=l97 lab=gb}
N 1240 1870 1215 1870 {}
C {devices/lab_pin.sym} 1215 1870 0 0 {name=l98 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 2050 0 0 {name=gbs W=10 L=0.5 nf=1 mult=1 ad=2.9 as=2.9 pd=20.58 ps=20.58 nrd=0.014 nrs=0.014 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {10/0.5 x1} 90 2062 0 0 0.2 0.2 {}
N 80 2020 80 2005 {}
C {devices/lab_pin.sym} 80 2005 0 0 {name=l99 lab=vout}
N 40 2050 15 2050 {}
C {devices/lab_pin.sym} 15 2050 0 0 {name=l100 lab=go}
N 80 2080 80 2095 {}
C {devices/lab_pin.sym} 80 2095 0 0 {name=l101 lab=gbx}
N 80 2050 115 2050 {}
C {devices/lab_pin.sym} 115 2050 0 1 {name=l102 lab=vss}
