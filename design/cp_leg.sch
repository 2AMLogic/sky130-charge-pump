v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Main flying capacitor, drive and transfer switches} 0 -220 0 0 0.65 0.65 {}
C {devices/iopin.sym} 0 -160 0 0 {name=p0 lab=vin}
C {devices/iopin.sym} 100 -160 0 0 {name=p1 lab=vss}
C {devices/iopin.sym} 200 -160 0 0 {name=p2 lab=out}
C {devices/iopin.sym} 300 -160 0 0 {name=p3 lab=en}
C {devices/iopin.sym} 400 -160 0 0 {name=p4 lab=phase}
C {devices/iopin.sym} 500 -160 0 0 {name=p5 lab=run}
C {devices/iopin.sym} 600 -160 0 0 {name=p6 lab=wait}
C {devices/iopin.sym} 700 -160 0 0 {name=p7 lab=isolate}
C {devices/iopin.sym} 0 -130 0 0 {name=p8 lab=iso_set}
C {devices/iopin.sym} 100 -130 0 0 {name=p9 lab=plate}
C {devices/iopin.sym} 200 -130 0 0 {name=p10 lab=well}
C {devices/iopin.sym} 300 -130 0 0 {name=p11 lab=fly}
C {devices/iopin.sym} 400 -130 0 0 {name=p12 lab=opp}
C {devices/iopin.sym} 500 -130 0 0 {name=p13 lab=vhi}
C {devices/iopin.sym} 600 -130 0 0 {name=p14 lab=vlo}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 80 0 0 {name=_na W=10 L=0.5 mult=1 nrd=0.014 nrs=0.014 ad=2.9 as=2.9 pd=20.58 ps=20.58}
N 120 50 120 30 {}
C {devices/lab_pin.sym} 120 30 0 0 {name=l0_0 lab=bar}
N 80 80 50 80 {}
C {devices/lab_pin.sym} 50 80 0 0 {name=l0_1 lab=phase}
N 120 110 120 130 {}
C {devices/lab_pin.sym} 120 130 0 0 {name=l0_2 lab=mid}
N 120 80 165 80 {}
C {devices/lab_pin.sym} 165 80 0 1 {name=l0_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 480 80 0 0 {name=_nb W=10 L=0.5 mult=1 nrd=0.014 nrs=0.014 ad=2.9 as=2.9 pd=20.58 ps=20.58}
N 500 50 500 30 {}
C {devices/lab_pin.sym} 500 30 0 0 {name=l1_0 lab=mid}
N 460 80 430 80 {}
C {devices/lab_pin.sym} 430 80 0 0 {name=l1_1 lab=run}
N 500 110 500 130 {}
C {devices/lab_pin.sym} 500 130 0 0 {name=l1_2 lab=vlo}
N 500 80 545 80 {}
C {devices/lab_pin.sym} 545 80 0 1 {name=l1_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 860 80 0 0 {name=_pa W=10 L=0.5 mult=1 nrd=0.014 nrs=0.014 ad=2.9 as=2.9 pd=20.58 ps=20.58}
N 880 110 880 130 {}
C {devices/lab_pin.sym} 880 130 0 0 {name=l2_0 lab=bar}
N 840 80 810 80 {}
C {devices/lab_pin.sym} 810 80 0 0 {name=l2_1 lab=phase}
N 880 50 880 30 {}
C {devices/lab_pin.sym} 880 30 0 0 {name=l2_2 lab=vhi}
N 880 80 925 80 {}
C {devices/lab_pin.sym} 925 80 0 1 {name=l2_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 80 0 0 {name=_pb W=10 L=0.5 mult=1 nrd=0.014 nrs=0.014 ad=2.9 as=2.9 pd=20.58 ps=20.58}
N 1260 110 1260 130 {}
C {devices/lab_pin.sym} 1260 130 0 0 {name=l3_0 lab=bar}
N 1220 80 1190 80 {}
C {devices/lab_pin.sym} 1190 80 0 0 {name=l3_1 lab=run}
N 1260 50 1260 30 {}
C {devices/lab_pin.sym} 1260 30 0 0 {name=l3_2 lab=vhi}
N 1260 80 1305 80 {}
C {devices/lab_pin.sym} 1305 80 0 1 {name=l3_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 260 0 0 {name=small_n W=5 L=0.5 mult=1 nrd=0.028 nrs=0.028 ad=1.45 as=1.45 pd=10.58 ps=10.58}
N 120 230 120 210 {}
C {devices/lab_pin.sym} 120 210 0 0 {name=l4_0 lab=pos}
N 80 260 50 260 {}
C {devices/lab_pin.sym} 50 260 0 0 {name=l4_1 lab=bar}
N 120 290 120 310 {}
C {devices/lab_pin.sym} 120 310 0 0 {name=l4_2 lab=vlo}
N 120 260 165 260 {}
C {devices/lab_pin.sym} 165 260 0 1 {name=l4_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 260 0 0 {name=small_p W=10 L=0.5 mult=1 nrd=0.014 nrs=0.014 ad=2.9 as=2.9 pd=20.58 ps=20.58}
N 500 290 500 310 {}
C {devices/lab_pin.sym} 500 310 0 0 {name=l5_0 lab=pos}
N 460 260 430 260 {}
C {devices/lab_pin.sym} 430 260 0 0 {name=l5_1 lab=bar}
N 500 230 500 210 {}
C {devices/lab_pin.sym} 500 210 0 0 {name=l5_2 lab=vhi}
N 500 260 545 260 {}
C {devices/lab_pin.sym} 545 260 0 1 {name=l5_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 860 260 0 0 {name=mid_n W=10 L=0.5 mult=4 nrd=0.014 nrs=0.014 ad=2.9 as=2.9 pd=20.58 ps=20.58}
N 880 230 880 210 {}
C {devices/lab_pin.sym} 880 210 0 0 {name=l6_0 lab=neg}
N 840 260 810 260 {}
C {devices/lab_pin.sym} 810 260 0 0 {name=l6_1 lab=pos}
N 880 290 880 310 {}
C {devices/lab_pin.sym} 880 310 0 0 {name=l6_2 lab=vlo}
N 880 260 925 260 {}
C {devices/lab_pin.sym} 925 260 0 1 {name=l6_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 260 0 0 {name=mid_p W=20 L=0.5 mult=4 nrd=0.007 nrs=0.007 ad=5.8 as=5.8 pd=40.58 ps=40.58}
N 1260 290 1260 310 {}
C {devices/lab_pin.sym} 1260 310 0 0 {name=l7_0 lab=neg}
N 1220 260 1190 260 {}
C {devices/lab_pin.sym} 1190 260 0 0 {name=l7_1 lab=pos}
N 1260 230 1260 210 {}
C {devices/lab_pin.sym} 1260 210 0 0 {name=l7_2 lab=vhi}
N 1260 260 1305 260 {}
C {devices/lab_pin.sym} 1305 260 0 1 {name=l7_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 440 0 0 {name=power_n W=20 L=0.5 mult=50 nrd=0.007 nrs=0.007 ad=5.8 as=5.8 pd=40.58 ps=40.58}
N 120 410 120 390 {}
C {devices/lab_pin.sym} 120 390 0 0 {name=l8_0 lab=drive}
N 80 440 50 440 {}
C {devices/lab_pin.sym} 50 440 0 0 {name=l8_1 lab=neg}
N 120 470 120 490 {}
C {devices/lab_pin.sym} 120 490 0 0 {name=l8_2 lab=vlo}
N 120 440 165 440 {}
C {devices/lab_pin.sym} 165 440 0 1 {name=l8_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 440 0 0 {name=power_p W=25 L=0.5 mult=50 nrd=0.0056 nrs=0.0056 ad=7.25 as=7.25 pd=50.58 ps=50.58}
N 500 470 500 490 {}
C {devices/lab_pin.sym} 500 490 0 0 {name=l9_0 lab=drive}
N 460 440 430 440 {}
C {devices/lab_pin.sym} 430 440 0 0 {name=l9_1 lab=neg}
N 500 410 500 390 {}
C {devices/lab_pin.sym} 500 390 0 0 {name=l9_2 lab=plate}
N 500 440 545 440 {}
C {devices/lab_pin.sym} 545 440 0 1 {name=l9_3 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 860 440 0 0 {name=fly W=50 L=50 MF=150}
N 860 410 860 390 {}
C {devices/lab_pin.sym} 860 390 0 0 {name=l10_0 lab=fly}
N 860 470 860 490 {}
C {devices/lab_pin.sym} 860 490 0 0 {name=l10_1 lab=drive}
C {devices/capa.sym} 1240 440 0 0 {name=cfly1_bottom value=6.0345p}
N 1240 410 1240 390 {}
C {devices/lab_pin.sym} 1240 390 0 0 {name=l11_0 lab=drive}
N 1240 470 1240 490 {}
C {devices/lab_pin.sym} 1240 490 0 0 {name=l11_1 lab=vss}
C {devices/capa.sym} 100 620 0 0 {name=cfly1_top value=7.5p}
N 100 590 100 570 {}
C {devices/lab_pin.sym} 100 570 0 0 {name=l12_0 lab=fly}
N 100 650 100 670 {}
C {devices/lab_pin.sym} 100 670 0 0 {name=l12_1 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 480 620 0 0 {name=in W=25 L=0.5 mult=100 nrd=0.0056 nrs=0.0056 ad=7.25 as=7.25 pd=50.58 ps=50.58}
N 500 590 500 570 {}
C {devices/lab_pin.sym} 500 570 0 0 {name=l13_0 lab=fly}
N 460 620 430 620 {}
C {devices/lab_pin.sym} 430 620 0 0 {name=l13_1 lab=opp}
N 500 650 500 670 {}
C {devices/lab_pin.sym} 500 670 0 0 {name=l13_2 lab=vin}
N 500 620 545 620 {}
C {devices/lab_pin.sym} 545 620 0 1 {name=l13_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 860 620 0 0 {name=out W=25 L=0.5 mult=60 nrd=0.0056 nrs=0.0056 ad=7.25 as=7.25 pd=50.58 ps=50.58}
N 880 650 880 670 {}
C {devices/lab_pin.sym} 880 670 0 0 {name=l14_0 lab=fly}
N 840 620 810 620 {}
C {devices/lab_pin.sym} 810 620 0 0 {name=l14_1 lab=gate}
N 880 590 880 570 {}
C {devices/lab_pin.sym} 880 570 0 0 {name=l14_2 lab=out}
N 880 620 925 620 {}
C {devices/lab_pin.sym} 925 620 0 1 {name=l14_3 lab=well}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 620 0 0 {name=pass W=12 L=0.5 mult=8 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.48 as=3.48 pd=24.58 ps=24.58}
N 1260 650 1260 670 {}
C {devices/lab_pin.sym} 1260 670 0 0 {name=l15_0 lab=gate}
N 1220 620 1190 620 {}
C {devices/lab_pin.sym} 1190 620 0 0 {name=l15_1 lab=isolate}
N 1260 590 1260 570 {}
C {devices/lab_pin.sym} 1260 570 0 0 {name=l15_2 lab=opp}
N 1260 620 1305 620 {}
C {devices/lab_pin.sym} 1305 620 0 1 {name=l15_3 lab=well}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 800 0 0 {name=initial W=12 L=0.5 mult=8 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.48 as=3.48 pd=24.58 ps=24.58}
N 120 770 120 750 {}
C {devices/lab_pin.sym} 120 750 0 0 {name=l16_0 lab=vin}
N 80 800 50 800 {}
C {devices/lab_pin.sym} 50 800 0 0 {name=l16_1 lab=en}
N 120 830 120 850 {}
C {devices/lab_pin.sym} 120 850 0 0 {name=l16_2 lab=fly}
N 120 800 165 800 {}
C {devices/lab_pin.sym} 165 800 0 1 {name=l16_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 800 0 0 {name=keeper W=20 L=0.5 mult=4 nrd=0.007 nrs=0.007 ad=5.8 as=5.8 pd=40.58 ps=40.58}
N 500 830 500 850 {}
C {devices/lab_pin.sym} 500 850 0 0 {name=l17_0 lab=gate}
N 460 800 430 800 {}
C {devices/lab_pin.sym} 430 800 0 0 {name=l17_1 lab=iso_set}
N 500 770 500 750 {}
C {devices/lab_pin.sym} 500 750 0 0 {name=l17_2 lab=well}
N 500 800 545 800 {}
C {devices/lab_pin.sym} 545 800 0 1 {name=l17_3 lab=well}
C {sky130_fd_pr/res_high_po.sym} 860 800 0 0 {name=gatebias W=2 L=11087.3 mult=1}
N 860 830 860 850 {}
C {devices/lab_pin.sym} 860 850 0 0 {name=l18_0 lab=well}
N 860 770 860 750 {}
C {devices/lab_pin.sym} 860 750 0 0 {name=l18_1 lab=gate}
N 840 800 810 800 {}
C {devices/lab_pin.sym} 810 800 0 0 {name=l18_2 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1240 800 0 0 {name=off W=3 L=0.5 mult=1 nrd=0.0466666666667 nrs=0.0466666666667 ad=0.87 as=0.87 pd=6.58 ps=6.58}
N 1260 770 1260 750 {}
C {devices/lab_pin.sym} 1260 750 0 0 {name=l19_0 lab=fly}
N 1220 800 1190 800 {}
C {devices/lab_pin.sym} 1190 800 0 0 {name=l19_1 lab=wait}
N 1260 830 1260 850 {}
C {devices/lab_pin.sym} 1260 850 0 0 {name=l19_2 lab=vss}
N 1260 800 1305 800 {}
C {devices/lab_pin.sym} 1305 800 0 1 {name=l19_3 lab=vss}
