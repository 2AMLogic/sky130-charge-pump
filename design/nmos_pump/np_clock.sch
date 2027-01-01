v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Delayed ring oscillator and phase buffers} 0 -220 0 0 0.65 0.65 {}
C {devices/iopin.sym} 0 -160 0 0 {name=p0 lab=vin}
C {devices/iopin.sym} 100 -160 0 0 {name=p1 lab=vss}
C {devices/iopin.sym} 200 -160 0 0 {name=p2 lab=en}
C {devices/iopin.sym} 300 -160 0 0 {name=p3 lab=vhi}
C {devices/iopin.sym} 400 -160 0 0 {name=p4 lab=vlo}
C {devices/iopin.sym} 500 -160 0 0 {name=p5 lab=m1}
C {devices/iopin.sym} 600 -160 0 0 {name=p6 lab=m2}
T {Start delay: hold the ring until both rails are positive} 0 -10 0 0 0.4 0.4 {}
C {sky130_fd_pr/res_high_po.sym} 60 90 0 0 {name=rdly W=2 L=123 model=res_high_po spiceprefix=X mult=1}
N 60 60 60 45 {}
C {devices/lab_pin.sym} 60 45 0 0 {name=l1 lab=vhi}
N 60 120 60 135 {}
C {devices/lab_pin.sym} 60 135 0 0 {name=l2 lab=dly}
N 40 90 15 90 {}
C {devices/lab_pin.sym} 15 90 0 0 {name=l3 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 360 90 0 0 {name=cdly model=cap_mim_m3_1 W=50 L=50 MF=1 spiceprefix=X}
N 360 60 360 45 {}
C {devices/lab_pin.sym} 360 45 0 0 {name=l4 lab=dly}
N 360 120 360 135 {}
C {devices/lab_pin.sym} 360 135 0 0 {name=l5 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 660 90 0 0 {name=h1_n W=2 L=0.5 nf=1 mult=1 ad=0.58 as=0.58 pd=4.58 ps=4.58 nrd=0.07 nrs=0.07 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {2/0.5 x1} 690 102 0 0 0.2 0.2 {}
N 680 60 680 45 {}
C {devices/lab_pin.sym} 680 45 0 0 {name=l6 lab=hx}
N 640 90 615 90 {}
C {devices/lab_pin.sym} 615 90 0 0 {name=l7 lab=dly}
N 680 120 680 135 {}
C {devices/lab_pin.sym} 680 135 0 0 {name=l8 lab=vlo}
N 680 90 715 90 {}
C {devices/lab_pin.sym} 715 90 0 1 {name=l9 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 960 90 0 0 {name=h1_p W=4 L=0.5 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.035 nrs=0.035 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {4/0.5 x1} 990 102 0 0 0.2 0.2 {}
N 980 120 980 135 {}
C {devices/lab_pin.sym} 980 135 0 0 {name=l10 lab=hx}
N 940 90 915 90 {}
C {devices/lab_pin.sym} 915 90 0 0 {name=l11 lab=dly}
N 980 60 980 45 {}
C {devices/lab_pin.sym} 980 45 0 0 {name=l12 lab=vhi}
N 980 90 1015 90 {}
C {devices/lab_pin.sym} 1015 90 0 1 {name=l13 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1260 90 0 0 {name=h2_n W=2 L=0.5 nf=1 mult=1 ad=0.58 as=0.58 pd=4.58 ps=4.58 nrd=0.07 nrs=0.07 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {2/0.5 x1} 1290 102 0 0 0.2 0.2 {}
N 1280 60 1280 45 {}
C {devices/lab_pin.sym} 1280 45 0 0 {name=l14 lab=hy}
N 1240 90 1215 90 {}
C {devices/lab_pin.sym} 1215 90 0 0 {name=l15 lab=hx}
N 1280 120 1280 135 {}
C {devices/lab_pin.sym} 1280 135 0 0 {name=l16 lab=vlo}
N 1280 90 1315 90 {}
C {devices/lab_pin.sym} 1315 90 0 1 {name=l17 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 60 270 0 0 {name=h2_p W=4 L=0.5 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.035 nrs=0.035 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {4/0.5 x1} 90 282 0 0 0.2 0.2 {}
N 80 300 80 315 {}
C {devices/lab_pin.sym} 80 315 0 0 {name=l18 lab=hy}
N 40 270 15 270 {}
C {devices/lab_pin.sym} 15 270 0 0 {name=l19 lab=hx}
N 80 240 80 225 {}
C {devices/lab_pin.sym} 80 225 0 0 {name=l20 lab=vhi}
N 80 270 115 270 {}
C {devices/lab_pin.sym} 115 270 0 1 {name=l21 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 360 270 0 0 {name=h3_n W=2 L=0.5 nf=1 mult=1 ad=0.58 as=0.58 pd=4.58 ps=4.58 nrd=0.07 nrs=0.07 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {2/0.5 x1} 390 282 0 0 0.2 0.2 {}
N 380 240 380 225 {}
C {devices/lab_pin.sym} 380 225 0 0 {name=l22 lab=hold}
N 340 270 315 270 {}
C {devices/lab_pin.sym} 315 270 0 0 {name=l23 lab=hy}
N 380 300 380 315 {}
C {devices/lab_pin.sym} 380 315 0 0 {name=l24 lab=vlo}
N 380 270 415 270 {}
C {devices/lab_pin.sym} 415 270 0 1 {name=l25 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 660 270 0 0 {name=h3_p W=4 L=0.5 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.035 nrs=0.035 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {4/0.5 x1} 690 282 0 0 0.2 0.2 {}
N 680 300 680 315 {}
C {devices/lab_pin.sym} 680 315 0 0 {name=l26 lab=hold}
N 640 270 615 270 {}
C {devices/lab_pin.sym} 615 270 0 0 {name=l27 lab=hy}
N 680 240 680 225 {}
C {devices/lab_pin.sym} 680 225 0 0 {name=l28 lab=vhi}
N 680 270 715 270 {}
C {devices/lab_pin.sym} 715 270 0 1 {name=l29 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 960 270 0 0 {name=hold W=10 L=0.5 nf=1 mult=1 ad=2.9 as=2.9 pd=20.58 ps=20.58 nrd=0.014 nrs=0.014 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {10/0.5 x1} 990 282 0 0 0.2 0.2 {}
N 980 240 980 225 {}
C {devices/lab_pin.sym} 980 225 0 0 {name=l30 lab=r0}
N 940 270 915 270 {}
C {devices/lab_pin.sym} 915 270 0 0 {name=l31 lab=hold}
N 980 300 980 315 {}
C {devices/lab_pin.sym} 980 315 0 0 {name=l32 lab=vlo}
N 980 270 1015 270 {}
C {devices/lab_pin.sym} 1015 270 0 1 {name=l33 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1260 270 0 0 {name=jhold model=cap_mim_m3_1 W=2 L=2 MF=1 spiceprefix=X}
N 1260 240 1260 225 {}
C {devices/lab_pin.sym} 1260 225 0 0 {name=l34 lab=en}
N 1260 300 1260 315 {}
C {devices/lab_pin.sym} 1260 315 0 0 {name=l35 lab=hold}
T {Five-stage ring} 0 480 0 0 0.4 0.4 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 580 0 0 {name=ring0_n W=3 L=1 nf=1 mult=1 ad=0.87 as=0.87 pd=6.58 ps=6.58 nrd=0.046667 nrs=0.046667 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {3/1 x1} 90 592 0 0 0.2 0.2 {}
N 80 550 80 535 {}
C {devices/lab_pin.sym} 80 535 0 0 {name=l36 lab=r1}
N 40 580 15 580 {}
C {devices/lab_pin.sym} 15 580 0 0 {name=l37 lab=r0}
N 80 610 80 625 {}
C {devices/lab_pin.sym} 80 625 0 0 {name=l38 lab=vlo}
N 80 580 115 580 {}
C {devices/lab_pin.sym} 115 580 0 1 {name=l39 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 360 580 0 0 {name=ring0_p W=6 L=1 nf=1 mult=1 ad=1.74 as=1.74 pd=12.58 ps=12.58 nrd=0.023333 nrs=0.023333 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {6/1 x1} 390 592 0 0 0.2 0.2 {}
N 380 610 380 625 {}
C {devices/lab_pin.sym} 380 625 0 0 {name=l40 lab=r1}
N 340 580 315 580 {}
C {devices/lab_pin.sym} 315 580 0 0 {name=l41 lab=r0}
N 380 550 380 535 {}
C {devices/lab_pin.sym} 380 535 0 0 {name=l42 lab=vhi}
N 380 580 415 580 {}
C {devices/lab_pin.sym} 415 580 0 1 {name=l43 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 660 580 0 0 {name=cr0 model=cap_mim_m3_1 W=22 L=22 MF=1 spiceprefix=X}
N 660 550 660 535 {}
C {devices/lab_pin.sym} 660 535 0 0 {name=l44 lab=r1}
N 660 610 660 625 {}
C {devices/lab_pin.sym} 660 625 0 0 {name=l45 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 960 580 0 0 {name=ring1_n W=3 L=1 nf=1 mult=1 ad=0.87 as=0.87 pd=6.58 ps=6.58 nrd=0.046667 nrs=0.046667 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {3/1 x1} 990 592 0 0 0.2 0.2 {}
N 980 550 980 535 {}
C {devices/lab_pin.sym} 980 535 0 0 {name=l46 lab=r2}
N 940 580 915 580 {}
C {devices/lab_pin.sym} 915 580 0 0 {name=l47 lab=r1}
N 980 610 980 625 {}
C {devices/lab_pin.sym} 980 625 0 0 {name=l48 lab=vlo}
N 980 580 1015 580 {}
C {devices/lab_pin.sym} 1015 580 0 1 {name=l49 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1260 580 0 0 {name=ring1_p W=6 L=1 nf=1 mult=1 ad=1.74 as=1.74 pd=12.58 ps=12.58 nrd=0.023333 nrs=0.023333 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {6/1 x1} 1290 592 0 0 0.2 0.2 {}
N 1280 610 1280 625 {}
C {devices/lab_pin.sym} 1280 625 0 0 {name=l50 lab=r2}
N 1240 580 1215 580 {}
C {devices/lab_pin.sym} 1215 580 0 0 {name=l51 lab=r1}
N 1280 550 1280 535 {}
C {devices/lab_pin.sym} 1280 535 0 0 {name=l52 lab=vhi}
N 1280 580 1315 580 {}
C {devices/lab_pin.sym} 1315 580 0 1 {name=l53 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 60 760 0 0 {name=cr1 model=cap_mim_m3_1 W=22 L=22 MF=1 spiceprefix=X}
N 60 730 60 715 {}
C {devices/lab_pin.sym} 60 715 0 0 {name=l54 lab=r2}
N 60 790 60 805 {}
C {devices/lab_pin.sym} 60 805 0 0 {name=l55 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 360 760 0 0 {name=ring2_n W=3 L=1 nf=1 mult=1 ad=0.87 as=0.87 pd=6.58 ps=6.58 nrd=0.046667 nrs=0.046667 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {3/1 x1} 390 772 0 0 0.2 0.2 {}
N 380 730 380 715 {}
C {devices/lab_pin.sym} 380 715 0 0 {name=l56 lab=r3}
N 340 760 315 760 {}
C {devices/lab_pin.sym} 315 760 0 0 {name=l57 lab=r2}
N 380 790 380 805 {}
C {devices/lab_pin.sym} 380 805 0 0 {name=l58 lab=vlo}
N 380 760 415 760 {}
C {devices/lab_pin.sym} 415 760 0 1 {name=l59 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 660 760 0 0 {name=ring2_p W=6 L=1 nf=1 mult=1 ad=1.74 as=1.74 pd=12.58 ps=12.58 nrd=0.023333 nrs=0.023333 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {6/1 x1} 690 772 0 0 0.2 0.2 {}
N 680 790 680 805 {}
C {devices/lab_pin.sym} 680 805 0 0 {name=l60 lab=r3}
N 640 760 615 760 {}
C {devices/lab_pin.sym} 615 760 0 0 {name=l61 lab=r2}
N 680 730 680 715 {}
C {devices/lab_pin.sym} 680 715 0 0 {name=l62 lab=vhi}
N 680 760 715 760 {}
C {devices/lab_pin.sym} 715 760 0 1 {name=l63 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 960 760 0 0 {name=cr2 model=cap_mim_m3_1 W=22 L=22 MF=1 spiceprefix=X}
N 960 730 960 715 {}
C {devices/lab_pin.sym} 960 715 0 0 {name=l64 lab=r3}
N 960 790 960 805 {}
C {devices/lab_pin.sym} 960 805 0 0 {name=l65 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1260 760 0 0 {name=ring3_n W=3 L=1 nf=1 mult=1 ad=0.87 as=0.87 pd=6.58 ps=6.58 nrd=0.046667 nrs=0.046667 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {3/1 x1} 1290 772 0 0 0.2 0.2 {}
N 1280 730 1280 715 {}
C {devices/lab_pin.sym} 1280 715 0 0 {name=l66 lab=r4}
N 1240 760 1215 760 {}
C {devices/lab_pin.sym} 1215 760 0 0 {name=l67 lab=r3}
N 1280 790 1280 805 {}
C {devices/lab_pin.sym} 1280 805 0 0 {name=l68 lab=vlo}
N 1280 760 1315 760 {}
C {devices/lab_pin.sym} 1315 760 0 1 {name=l69 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 60 940 0 0 {name=ring3_p W=6 L=1 nf=1 mult=1 ad=1.74 as=1.74 pd=12.58 ps=12.58 nrd=0.023333 nrs=0.023333 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {6/1 x1} 90 952 0 0 0.2 0.2 {}
N 80 970 80 985 {}
C {devices/lab_pin.sym} 80 985 0 0 {name=l70 lab=r4}
N 40 940 15 940 {}
C {devices/lab_pin.sym} 15 940 0 0 {name=l71 lab=r3}
N 80 910 80 895 {}
C {devices/lab_pin.sym} 80 895 0 0 {name=l72 lab=vhi}
N 80 940 115 940 {}
C {devices/lab_pin.sym} 115 940 0 1 {name=l73 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 360 940 0 0 {name=cr3 model=cap_mim_m3_1 W=22 L=22 MF=1 spiceprefix=X}
N 360 910 360 895 {}
C {devices/lab_pin.sym} 360 895 0 0 {name=l74 lab=r4}
N 360 970 360 985 {}
C {devices/lab_pin.sym} 360 985 0 0 {name=l75 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 660 940 0 0 {name=ring4_n W=3 L=1 nf=1 mult=1 ad=0.87 as=0.87 pd=6.58 ps=6.58 nrd=0.046667 nrs=0.046667 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {3/1 x1} 690 952 0 0 0.2 0.2 {}
N 680 910 680 895 {}
C {devices/lab_pin.sym} 680 895 0 0 {name=l76 lab=r0}
N 640 940 615 940 {}
C {devices/lab_pin.sym} 615 940 0 0 {name=l77 lab=r4}
N 680 970 680 985 {}
C {devices/lab_pin.sym} 680 985 0 0 {name=l78 lab=vlo}
N 680 940 715 940 {}
C {devices/lab_pin.sym} 715 940 0 1 {name=l79 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 960 940 0 0 {name=ring4_p W=6 L=1 nf=1 mult=1 ad=1.74 as=1.74 pd=12.58 ps=12.58 nrd=0.023333 nrs=0.023333 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {6/1 x1} 990 952 0 0 0.2 0.2 {}
N 980 970 980 985 {}
C {devices/lab_pin.sym} 980 985 0 0 {name=l80 lab=r0}
N 940 940 915 940 {}
C {devices/lab_pin.sym} 915 940 0 0 {name=l81 lab=r4}
N 980 910 980 895 {}
C {devices/lab_pin.sym} 980 895 0 0 {name=l82 lab=vhi}
N 980 940 1015 940 {}
C {devices/lab_pin.sym} 1015 940 0 1 {name=l83 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1260 940 0 0 {name=cr4 model=cap_mim_m3_1 W=22 L=22 MF=1 spiceprefix=X}
N 1260 910 1260 895 {}
C {devices/lab_pin.sym} 1260 895 0 0 {name=l84 lab=r0}
N 1260 970 1260 985 {}
C {devices/lab_pin.sym} 1260 985 0 0 {name=l85 lab=vss}
T {Complementary phases} 0 1150 0 0 0.4 0.4 {}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 60 1250 0 0 {name=bm1_n W=20 L=0.5 nf=1 mult=1 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {20/0.5 x1} 90 1262 0 0 0.2 0.2 {}
N 80 1220 80 1205 {}
C {devices/lab_pin.sym} 80 1205 0 0 {name=l86 lab=m1}
N 40 1250 15 1250 {}
C {devices/lab_pin.sym} 15 1250 0 0 {name=l87 lab=r0}
N 80 1280 80 1295 {}
C {devices/lab_pin.sym} 80 1295 0 0 {name=l88 lab=vlo}
N 80 1250 115 1250 {}
C {devices/lab_pin.sym} 115 1250 0 1 {name=l89 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 360 1250 0 0 {name=bm1_p W=40 L=0.5 nf=1 mult=1 ad=11.6 as=11.6 pd=80.58 ps=80.58 nrd=0.0035 nrs=0.0035 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {40/0.5 x1} 390 1262 0 0 0.2 0.2 {}
N 380 1280 380 1295 {}
C {devices/lab_pin.sym} 380 1295 0 0 {name=l90 lab=m1}
N 340 1250 315 1250 {}
C {devices/lab_pin.sym} 315 1250 0 0 {name=l91 lab=r0}
N 380 1220 380 1205 {}
C {devices/lab_pin.sym} 380 1205 0 0 {name=l92 lab=vhi}
N 380 1250 415 1250 {}
C {devices/lab_pin.sym} 415 1250 0 1 {name=l93 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 660 1250 0 0 {name=bx_n W=5 L=0.5 nf=1 mult=1 ad=1.45 as=1.45 pd=10.58 ps=10.58 nrd=0.028 nrs=0.028 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {5/0.5 x1} 690 1262 0 0 0.2 0.2 {}
N 680 1220 680 1205 {}
C {devices/lab_pin.sym} 680 1205 0 0 {name=l94 lab=mx}
N 640 1250 615 1250 {}
C {devices/lab_pin.sym} 615 1250 0 0 {name=l95 lab=r0}
N 680 1280 680 1295 {}
C {devices/lab_pin.sym} 680 1295 0 0 {name=l96 lab=vlo}
N 680 1250 715 1250 {}
C {devices/lab_pin.sym} 715 1250 0 1 {name=l97 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 960 1250 0 0 {name=bx_p W=10 L=0.5 nf=1 mult=1 ad=2.9 as=2.9 pd=20.58 ps=20.58 nrd=0.014 nrs=0.014 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {10/0.5 x1} 990 1262 0 0 0.2 0.2 {}
N 980 1280 980 1295 {}
C {devices/lab_pin.sym} 980 1295 0 0 {name=l98 lab=mx}
N 940 1250 915 1250 {}
C {devices/lab_pin.sym} 915 1250 0 0 {name=l99 lab=r0}
N 980 1220 980 1205 {}
C {devices/lab_pin.sym} 980 1205 0 0 {name=l100 lab=vhi}
N 980 1250 1015 1250 {}
C {devices/lab_pin.sym} 1015 1250 0 1 {name=l101 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1260 1250 0 0 {name=bm2_n W=20 L=0.5 nf=1 mult=1 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.007 nrs=0.007 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {20/0.5 x1} 1290 1262 0 0 0.2 0.2 {}
N 1280 1220 1280 1205 {}
C {devices/lab_pin.sym} 1280 1205 0 0 {name=l102 lab=m2}
N 1240 1250 1215 1250 {}
C {devices/lab_pin.sym} 1215 1250 0 0 {name=l103 lab=mx}
N 1280 1280 1280 1295 {}
C {devices/lab_pin.sym} 1280 1295 0 0 {name=l104 lab=vlo}
N 1280 1250 1315 1250 {}
C {devices/lab_pin.sym} 1315 1250 0 1 {name=l105 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 60 1430 0 0 {name=bm2_p W=40 L=0.5 nf=1 mult=1 ad=11.6 as=11.6 pd=80.58 ps=80.58 nrd=0.0035 nrs=0.0035 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {40/0.5 x1} 90 1442 0 0 0.2 0.2 {}
N 80 1460 80 1475 {}
C {devices/lab_pin.sym} 80 1475 0 0 {name=l106 lab=m2}
N 40 1430 15 1430 {}
C {devices/lab_pin.sym} 15 1430 0 0 {name=l107 lab=mx}
N 80 1400 80 1385 {}
C {devices/lab_pin.sym} 80 1385 0 0 {name=l108 lab=vhi}
N 80 1430 115 1430 {}
C {devices/lab_pin.sym} 115 1430 0 1 {name=l109 lab=vin}
