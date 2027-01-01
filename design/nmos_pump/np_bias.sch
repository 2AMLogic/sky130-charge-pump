v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Enable inverter, switched logic supply and bias} 0 -220 0 0 0.65 0.65 {}
C {devices/iopin.sym} 0 -160 0 0 {name=p0 lab=vin}
C {devices/iopin.sym} 100 -160 0 0 {name=p1 lab=vss}
C {devices/iopin.sym} 200 -160 0 0 {name=p2 lab=en}
C {devices/iopin.sym} 300 -160 0 0 {name=p3 lab=enb}
C {devices/iopin.sym} 400 -160 0 0 {name=p4 lab=vhi}
C {devices/iopin.sym} 500 -160 0 0 {name=p5 lab=vlo}
C {devices/iopin.sym} 600 -160 0 0 {name=p6 lab=ib}
T {Resistor-load enable inverter (no PMOS drain rests at VIN)} 0 -10 0 0 0.4 0.4 {}
C {sky130_fd_pr/res_high_po.sym} 60 90 0 0 {name=ren W=2 L=308 model=res_high_po spiceprefix=X mult=1}
N 60 60 60 45 {}
C {devices/lab_pin.sym} 60 45 0 0 {name=l1 lab=vin}
N 60 120 60 135 {}
C {devices/lab_pin.sym} 60 135 0 0 {name=l2 lab=enb}
N 40 90 15 90 {}
C {devices/lab_pin.sym} 15 90 0 0 {name=l3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 360 90 0 0 {name=casc W=4 L=0.5 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.035 nrs=0.035 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {4/0.5 x1} 390 102 0 0 0.2 0.2 {}
N 380 60 380 45 {}
C {devices/lab_pin.sym} 380 45 0 0 {name=l4 lab=enb}
N 340 90 315 90 {}
C {devices/lab_pin.sym} 315 90 0 0 {name=l5 lab=vin}
N 380 120 380 135 {}
C {devices/lab_pin.sym} 380 135 0 0 {name=l6 lab=enx}
N 380 90 415 90 {}
C {devices/lab_pin.sym} 415 90 0 1 {name=l7 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 660 90 0 0 {name=en W=4 L=0.5 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.035 nrs=0.035 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {4/0.5 x1} 690 102 0 0 0.2 0.2 {}
N 680 60 680 45 {}
C {devices/lab_pin.sym} 680 45 0 0 {name=l8 lab=enx}
N 640 90 615 90 {}
C {devices/lab_pin.sym} 615 90 0 0 {name=l9 lab=en}
N 680 120 680 135 {}
C {devices/lab_pin.sym} 680 135 0 0 {name=l10 lab=vss}
N 680 90 715 90 {}
C {devices/lab_pin.sym} 715 90 0 1 {name=l11 lab=vss}
T {Logic supply: header above, resistor below, static load between} 0 300 0 0 0.4 0.4 {}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 60 400 0 0 {name=hdr W=25 L=0.5 nf=1 mult=3 ad=7.25 as=7.25 pd=50.58 ps=50.58 nrd=0.0056 nrs=0.0056 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {25/0.5 x3} 90 412 0 0 0.2 0.2 {}
N 80 430 80 445 {}
C {devices/lab_pin.sym} 80 445 0 0 {name=l12 lab=vhi}
N 40 400 15 400 {}
C {devices/lab_pin.sym} 15 400 0 0 {name=l13 lab=enb}
N 80 370 80 355 {}
C {devices/lab_pin.sym} 80 355 0 0 {name=l14 lab=vin}
N 80 400 115 400 {}
C {devices/lab_pin.sym} 115 400 0 1 {name=l15 lab=vin}
C {sky130_fd_pr/res_high_po.sym} 360 400 0 0 {name=rvlo W=2 L=6 model=res_high_po spiceprefix=X mult=8}
N 360 370 360 355 {}
C {devices/lab_pin.sym} 360 355 0 0 {name=l16 lab=vlo}
N 360 430 360 445 {}
C {devices/lab_pin.sym} 360 445 0 0 {name=l17 lab=vss}
N 340 400 315 400 {}
C {devices/lab_pin.sym} 315 400 0 0 {name=l18 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 660 400 0 0 {name=rhl W=2 L=37 model=res_high_po spiceprefix=X mult=1}
N 660 370 660 355 {}
C {devices/lab_pin.sym} 660 355 0 0 {name=l19 lab=vhi}
N 660 430 660 445 {}
C {devices/lab_pin.sym} 660 445 0 0 {name=l20 lab=vlo}
N 640 400 615 400 {}
C {devices/lab_pin.sym} 615 400 0 0 {name=l21 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 960 400 0 0 {name=chi model=cap_mim_m3_1 W=50 L=50 MF=6 spiceprefix=X}
N 960 370 960 355 {}
C {devices/lab_pin.sym} 960 355 0 0 {name=l22 lab=vhi}
N 960 430 960 445 {}
C {devices/lab_pin.sym} 960 445 0 0 {name=l23 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1260 400 0 0 {name=clo model=cap_mim_m3_1 W=50 L=50 MF=8 spiceprefix=X}
N 1260 370 1260 355 {}
C {devices/lab_pin.sym} 1260 355 0 0 {name=l24 lab=vlo}
N 1260 430 1260 445 {}
C {devices/lab_pin.sym} 1260 445 0 0 {name=l25 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 60 580 0 0 {name=jhi model=cap_mim_m3_1 W=5 L=5 MF=1 spiceprefix=X}
N 60 550 60 535 {}
C {devices/lab_pin.sym} 60 535 0 0 {name=l26 lab=en}
N 60 610 60 625 {}
C {devices/lab_pin.sym} 60 625 0 0 {name=l27 lab=vhi}
T {Mirror bias} 0 790 0 0 0.4 0.4 {}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 60 890 0 0 {name=mpb W=4 L=2 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.035 nrs=0.035 sa=0 sb=0 sd=0 model=pfet_g5v0d10v5 spiceprefix=X}
T {4/2 x1} 90 902 0 0 0.2 0.2 {}
N 80 920 80 935 {}
C {devices/lab_pin.sym} 80 935 0 0 {name=l28 lab=ib}
N 40 890 15 890 {}
C {devices/lab_pin.sym} 15 890 0 0 {name=l29 lab=ib}
N 80 860 80 845 {}
C {devices/lab_pin.sym} 80 845 0 0 {name=l30 lab=vhi}
N 80 890 115 890 {}
C {devices/lab_pin.sym} 115 890 0 1 {name=l31 lab=vin}
C {sky130_fd_pr/res_high_po.sym} 360 890 0 0 {name=rib W=2 L=1231 model=res_high_po spiceprefix=X mult=1}
N 360 860 360 845 {}
C {devices/lab_pin.sym} 360 845 0 0 {name=l32 lab=ib}
N 360 920 360 935 {}
C {devices/lab_pin.sym} 360 935 0 0 {name=l33 lab=vss}
N 340 890 315 890 {}
C {devices/lab_pin.sym} 315 890 0 0 {name=l34 lab=vss}
