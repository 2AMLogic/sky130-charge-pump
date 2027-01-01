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
T {Auxiliary bank: a swings between VIN and the boosted level} 0 300 0 0 0.4 0.4 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 400 0 0 {name=ain W=25 L=0.5 nf=1 mult=4 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x4} 90 412 0 0 0.2 0.2 {}
N 80 370 80 355 {}
C {devices/lab_pin.sym} 80 355 0 0 {name=l19 lab=vin}
N 40 400 15 400 {}
C {devices/lab_pin.sym} 15 400 0 0 {name=l20 lab=aop}
N 80 430 80 445 {}
C {devices/lab_pin.sym} 80 445 0 0 {name=l21 lab=a}
N 80 400 115 400 {}
C {devices/lab_pin.sym} 115 400 0 1 {name=l22 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 360 400 0 0 {name=apre W=20 L=0.5 nf=1 mult=1 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {20/0.5 x1} 390 412 0 0 0.2 0.2 {}
N 380 370 380 355 {}
C {devices/lab_pin.sym} 380 355 0 0 {name=l23 lab=vin}
N 340 400 315 400 {}
C {devices/lab_pin.sym} 315 400 0 0 {name=l24 lab=en}
N 380 430 380 445 {}
C {devices/lab_pin.sym} 380 445 0 0 {name=l25 lab=a}
N 380 400 415 400 {}
C {devices/lab_pin.sym} 415 400 0 1 {name=l26 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 660 400 0 0 {name=ax model=cap_mim_m3_1 W=50 L=50 MF=12 spiceprefix=X}
N 660 370 660 355 {}
C {devices/lab_pin.sym} 660 355 0 0 {name=l27 lab=a}
N 660 430 660 445 {}
C {devices/lab_pin.sym} 660 445 0 0 {name=l28 lab=q}
C {devices/capa.sym} 960 400 0 0 {name=cax_bottom m=1 value=0.48276p}
N 960 370 960 355 {}
C {devices/lab_pin.sym} 960 355 0 0 {name=l29 lab=q}
N 960 430 960 445 {}
C {devices/lab_pin.sym} 960 445 0 0 {name=l30 lab=vss}
C {devices/capa.sym} 1260 400 0 0 {name=cax_top m=1 value=0.6p}
N 1260 370 1260 355 {}
C {devices/lab_pin.sym} 1260 355 0 0 {name=l31 lab=a}
N 1260 430 1260 445 {}
C {devices/lab_pin.sym} 1260 445 0 0 {name=l32 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 580 0 0 {name=qup W=25 L=0.5 nf=1 mult=4 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x4} 90 592 0 0 0.2 0.2 {}
N 80 550 80 535 {}
C {devices/lab_pin.sym} 80 535 0 0 {name=l33 lab=vx}
N 40 580 15 580 {}
C {devices/lab_pin.sym} 15 580 0 0 {name=l34 lab=b}
N 80 610 80 625 {}
C {devices/lab_pin.sym} 80 625 0 0 {name=l35 lab=q}
N 80 580 115 580 {}
C {devices/lab_pin.sym} 115 580 0 1 {name=l36 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 360 580 0 0 {name=qup2 W=40 L=0.5 nf=1 mult=1 ad=11.6 as=11.6 pd=80.58 ps=80.58 nrd=0.0035 nrs=0.0035 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {40/0.5 x1} 390 592 0 0 0.2 0.2 {}
N 380 550 380 535 {}
C {devices/lab_pin.sym} 380 535 0 0 {name=l37 lab=vx}
N 340 580 315 580 {}
C {devices/lab_pin.sym} 315 580 0 0 {name=l38 lab=m}
N 380 610 380 625 {}
C {devices/lab_pin.sym} 380 625 0 0 {name=l39 lab=q}
N 380 580 415 580 {}
C {devices/lab_pin.sym} 415 580 0 1 {name=l40 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 660 580 0 0 {name=qdn W=20 L=0.5 nf=1 mult=3 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {20/0.5 x3} 690 592 0 0 0.2 0.2 {}
N 680 550 680 535 {}
C {devices/lab_pin.sym} 680 535 0 0 {name=l41 lab=q}
N 640 580 615 580 {}
C {devices/lab_pin.sym} 615 580 0 0 {name=l42 lab=gp}
N 680 610 680 625 {}
C {devices/lab_pin.sym} 680 625 0 0 {name=l43 lab=vss}
N 680 580 715 580 {}
C {devices/lab_pin.sym} 715 580 0 1 {name=l44 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 960 580 0 0 {name=tq W=2 L=246 model=res_high_po spiceprefix=X mult=1}
N 960 550 960 535 {}
C {devices/lab_pin.sym} 960 535 0 0 {name=l45 lab=vhi}
N 960 610 960 625 {}
C {devices/lab_pin.sym} 960 625 0 0 {name=l46 lab=q}
N 940 580 915 580 {}
C {devices/lab_pin.sym} 915 580 0 0 {name=l47 lab=vss}
T {Level shifter supplied by a; n-well tied to its own source} 0 790 0 0 0.4 0.4 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 890 0 0 {name=bn W=25 L=0.5 nf=1 mult=2 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x2} 90 902 0 0 0.2 0.2 {}
N 80 860 80 845 {}
C {devices/lab_pin.sym} 80 845 0 0 {name=l48 lab=b}
N 40 890 15 890 {}
C {devices/lab_pin.sym} 15 890 0 0 {name=l49 lab=gn}
N 80 920 80 935 {}
C {devices/lab_pin.sym} 80 935 0 0 {name=l50 lab=vlo}
N 80 890 115 890 {}
C {devices/lab_pin.sym} 115 890 0 1 {name=l51 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 360 890 0 0 {name=bp W=20 L=0.5 nf=1 mult=2 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {20/0.5 x2} 390 902 0 0 0.2 0.2 {}
N 380 920 380 935 {}
C {devices/lab_pin.sym} 380 935 0 0 {name=l52 lab=b}
N 340 890 315 890 {}
C {devices/lab_pin.sym} 315 890 0 0 {name=l53 lab=gn}
N 380 860 380 845 {}
C {devices/lab_pin.sym} 380 845 0 0 {name=l54 lab=a}
N 380 890 415 890 {}
C {devices/lab_pin.sym} 415 890 0 1 {name=l55 lab=a}
C {sky130_fd_pr/res_high_po.sym} 660 890 0 0 {name=rtr W=2 L=154 model=res_high_po spiceprefix=X mult=1}
N 660 860 660 845 {}
C {devices/lab_pin.sym} 660 845 0 0 {name=l56 lab=b}
N 660 920 660 935 {}
C {devices/lab_pin.sym} 660 935 0 0 {name=l57 lab=vss}
N 640 890 615 890 {}
C {devices/lab_pin.sym} 615 890 0 0 {name=l58 lab=vss}
T {Main bank} 0 1100 0 0 0.4 0.4 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 1200 0 0 {name=in W=25 L=0.5 nf=1 mult=80 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x80} 90 1212 0 0 0.2 0.2 {}
N 80 1170 80 1155 {}
C {devices/lab_pin.sym} 80 1155 0 0 {name=l59 lab=vin}
N 40 1200 15 1200 {}
C {devices/lab_pin.sym} 15 1200 0 0 {name=l60 lab=aop}
N 80 1230 80 1245 {}
C {devices/lab_pin.sym} 80 1245 0 0 {name=l61 lab=f}
N 80 1200 115 1200 {}
C {devices/lab_pin.sym} 115 1200 0 1 {name=l62 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 360 1200 0 0 {name=fly model=cap_mim_m3_1 W=50 L=50 MF=90 spiceprefix=X}
N 360 1170 360 1155 {}
C {devices/lab_pin.sym} 360 1155 0 0 {name=l63 lab=f}
N 360 1230 360 1245 {}
C {devices/lab_pin.sym} 360 1245 0 0 {name=l64 lab=p}
C {devices/capa.sym} 660 1200 0 0 {name=cfly_bottom m=1 value=3.6207p}
N 660 1170 660 1155 {}
C {devices/lab_pin.sym} 660 1155 0 0 {name=l65 lab=p}
N 660 1230 660 1245 {}
C {devices/lab_pin.sym} 660 1245 0 0 {name=l66 lab=vss}
C {devices/capa.sym} 960 1200 0 0 {name=cfly_top m=1 value=4.5p}
N 960 1170 960 1155 {}
C {devices/lab_pin.sym} 960 1155 0 0 {name=l67 lab=f}
N 960 1230 960 1245 {}
C {devices/lab_pin.sym} 960 1245 0 0 {name=l68 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1260 1200 0 0 {name=pup W=25 L=0.5 nf=1 mult=24 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x24} 1290 1212 0 0 0.2 0.2 {}
N 1280 1170 1280 1155 {}
C {devices/lab_pin.sym} 1280 1155 0 0 {name=l69 lab=vpl}
N 1240 1200 1215 1200 {}
C {devices/lab_pin.sym} 1215 1200 0 0 {name=l70 lab=b}
N 1280 1230 1280 1245 {}
C {devices/lab_pin.sym} 1280 1245 0 0 {name=l71 lab=p}
N 1280 1200 1315 1200 {}
C {devices/lab_pin.sym} 1315 1200 0 1 {name=l72 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 1380 0 0 {name=pup2 W=25 L=0.5 nf=1 mult=2 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x2} 90 1392 0 0 0.2 0.2 {}
N 80 1350 80 1335 {}
C {devices/lab_pin.sym} 80 1335 0 0 {name=l73 lab=vpl}
N 40 1380 15 1380 {}
C {devices/lab_pin.sym} 15 1380 0 0 {name=l74 lab=m}
N 80 1410 80 1425 {}
C {devices/lab_pin.sym} 80 1425 0 0 {name=l75 lab=p}
N 80 1380 115 1380 {}
C {devices/lab_pin.sym} 115 1380 0 1 {name=l76 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 360 1380 0 0 {name=pdn W=25 L=0.5 nf=1 mult=20 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x20} 390 1392 0 0 0.2 0.2 {}
N 380 1350 380 1335 {}
C {devices/lab_pin.sym} 380 1335 0 0 {name=l77 lab=p}
N 340 1380 315 1380 {}
C {devices/lab_pin.sym} 315 1380 0 0 {name=l78 lab=gp}
N 380 1410 380 1425 {}
C {devices/lab_pin.sym} 380 1425 0 0 {name=l79 lab=vss}
N 380 1380 415 1380 {}
C {devices/lab_pin.sym} 415 1380 0 1 {name=l80 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 660 1380 0 0 {name=tp W=2 L=123 model=res_high_po spiceprefix=X mult=1}
N 660 1350 660 1335 {}
C {devices/lab_pin.sym} 660 1335 0 0 {name=l81 lab=vhi}
N 660 1410 660 1425 {}
C {devices/lab_pin.sym} 660 1425 0 0 {name=l82 lab=p}
N 640 1380 615 1380 {}
C {devices/lab_pin.sym} 615 1380 0 0 {name=l83 lab=vss}
T {Output switch: gate coupled from b, centred on gb by a resistor} 0 1590 0 0 0.4 0.4 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 1690 0 0 {name=out W=25 L=0.5 nf=1 mult=80 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x80} 90 1702 0 0 0.2 0.2 {}
N 80 1660 80 1645 {}
C {devices/lab_pin.sym} 80 1645 0 0 {name=l84 lab=f}
N 40 1690 15 1690 {}
C {devices/lab_pin.sym} 15 1690 0 0 {name=l85 lab=go}
N 80 1720 80 1735 {}
C {devices/lab_pin.sym} 80 1735 0 0 {name=l86 lab=vout}
N 80 1690 115 1690 {}
C {devices/lab_pin.sym} 115 1690 0 1 {name=l87 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 360 1690 0 0 {name=cg model=cap_mim_m3_1 W=50 L=50 MF=4 spiceprefix=X}
N 360 1660 360 1645 {}
C {devices/lab_pin.sym} 360 1645 0 0 {name=l88 lab=go}
N 360 1720 360 1735 {}
C {devices/lab_pin.sym} 360 1735 0 0 {name=l89 lab=b}
C {devices/capa.sym} 660 1690 0 0 {name=ccg_bottom m=1 value=0.16092p}
N 660 1660 660 1645 {}
C {devices/lab_pin.sym} 660 1645 0 0 {name=l90 lab=b}
N 660 1720 660 1735 {}
C {devices/lab_pin.sym} 660 1735 0 0 {name=l91 lab=vss}
C {devices/capa.sym} 960 1690 0 0 {name=ccg_top m=1 value=0.2p}
N 960 1660 960 1645 {}
C {devices/lab_pin.sym} 960 1645 0 0 {name=l92 lab=go}
N 960 1720 960 1735 {}
C {devices/lab_pin.sym} 960 1735 0 0 {name=l93 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 1260 1690 0 0 {name=rg W=2 L=123 model=res_high_po spiceprefix=X mult=1}
N 1260 1660 1260 1645 {}
C {devices/lab_pin.sym} 1260 1645 0 0 {name=l94 lab=go}
N 1260 1720 1260 1735 {}
C {devices/lab_pin.sym} 1260 1735 0 0 {name=l95 lab=gb}
N 1240 1690 1215 1690 {}
C {devices/lab_pin.sym} 1215 1690 0 0 {name=l96 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 1870 0 0 {name=gbs W=10 L=0.5 nf=1 mult=1 ad=2.9 as=2.9 pd=20.58 ps=20.58 nrd=0.014 nrs=0.014 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {10/0.5 x1} 90 1882 0 0 0.2 0.2 {}
N 80 1840 80 1825 {}
C {devices/lab_pin.sym} 80 1825 0 0 {name=l97 lab=vout}
N 40 1870 15 1870 {}
C {devices/lab_pin.sym} 15 1870 0 0 {name=l98 lab=go}
N 80 1900 80 1915 {}
C {devices/lab_pin.sym} 80 1915 0 0 {name=l99 lab=gbx}
N 80 1870 115 1870 {}
C {devices/lab_pin.sym} 115 1870 0 1 {name=l100 lab=vss}
