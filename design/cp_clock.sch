v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Enabled ring oscillator and rectifier timing} 0 -220 0 0 0.65 0.65 {}
C {devices/iopin.sym} 0 -160 0 0 {name=p0 lab=vin}
C {devices/iopin.sym} 100 -160 0 0 {name=p1 lab=vss}
C {devices/iopin.sym} 200 -160 0 0 {name=p2 lab=en}
C {devices/iopin.sym} 300 -160 0 0 {name=p3 lab=ring0}
C {devices/iopin.sym} 400 -160 0 0 {name=p4 lab=auxb}
C {devices/iopin.sym} 500 -160 0 0 {name=p5 lab=pulse1b}
C {devices/iopin.sym} 600 -160 0 0 {name=p6 lab=pulse2b}
C {devices/iopin.sym} 700 -160 0 0 {name=p7 lab=vhi}
C {devices/iopin.sym} 0 -130 0 0 {name=p8 lab=vlo}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 80 0 0 {name=osc_na W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 120 50 120 30 {}
C {devices/lab_pin.sym} 120 30 0 0 {name=l0_0 lab=ring0}
N 80 80 50 80 {}
C {devices/lab_pin.sym} 50 80 0 0 {name=l0_1 lab=ring3}
N 120 110 120 130 {}
C {devices/lab_pin.sym} 120 130 0 0 {name=l0_2 lab=osc_mid}
N 120 80 165 80 {}
C {devices/lab_pin.sym} 165 80 0 1 {name=l0_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 480 80 0 0 {name=osc_nb W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 500 50 500 30 {}
C {devices/lab_pin.sym} 500 30 0 0 {name=l1_0 lab=osc_mid}
N 460 80 430 80 {}
C {devices/lab_pin.sym} 430 80 0 0 {name=l1_1 lab=en}
N 500 110 500 130 {}
C {devices/lab_pin.sym} 500 130 0 0 {name=l1_2 lab=vlo}
N 500 80 545 80 {}
C {devices/lab_pin.sym} 545 80 0 1 {name=l1_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 860 80 0 0 {name=osc_pa W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 880 110 880 130 {}
C {devices/lab_pin.sym} 880 130 0 0 {name=l2_0 lab=ring0}
N 840 80 810 80 {}
C {devices/lab_pin.sym} 810 80 0 0 {name=l2_1 lab=ring3}
N 880 50 880 30 {}
C {devices/lab_pin.sym} 880 30 0 0 {name=l2_2 lab=vhi}
N 880 80 925 80 {}
C {devices/lab_pin.sym} 925 80 0 1 {name=l2_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 80 0 0 {name=osc_pb W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 1260 110 1260 130 {}
C {devices/lab_pin.sym} 1260 130 0 0 {name=l3_0 lab=ring0}
N 1220 80 1190 80 {}
C {devices/lab_pin.sym} 1190 80 0 0 {name=l3_1 lab=en}
N 1260 50 1260 30 {}
C {devices/lab_pin.sym} 1260 30 0 0 {name=l3_2 lab=vhi}
N 1260 80 1305 80 {}
C {devices/lab_pin.sym} 1305 80 0 1 {name=l3_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 260 0 0 {name=ring1_n W=3 L=0.5 mult=1 nrd=0.0466666666667 nrs=0.0466666666667 ad=0.87 as=0.87 pd=6.58 ps=6.58}
N 120 230 120 210 {}
C {devices/lab_pin.sym} 120 210 0 0 {name=l4_0 lab=r1}
N 80 260 50 260 {}
C {devices/lab_pin.sym} 50 260 0 0 {name=l4_1 lab=ring0}
N 120 290 120 310 {}
C {devices/lab_pin.sym} 120 310 0 0 {name=l4_2 lab=vlo}
N 120 260 165 260 {}
C {devices/lab_pin.sym} 165 260 0 1 {name=l4_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 260 0 0 {name=ring1_p W=6 L=0.5 mult=1 nrd=0.0233333333333 nrs=0.0233333333333 ad=1.74 as=1.74 pd=12.58 ps=12.58}
N 500 290 500 310 {}
C {devices/lab_pin.sym} 500 310 0 0 {name=l5_0 lab=r1}
N 460 260 430 260 {}
C {devices/lab_pin.sym} 430 260 0 0 {name=l5_1 lab=ring0}
N 500 230 500 210 {}
C {devices/lab_pin.sym} 500 210 0 0 {name=l5_2 lab=vhi}
N 500 260 545 260 {}
C {devices/lab_pin.sym} 545 260 0 1 {name=l5_3 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 860 260 0 0 {name=rload1 W=32 L=32 MF=1}
N 860 230 860 210 {}
C {devices/lab_pin.sym} 860 210 0 0 {name=l6_0 lab=r1}
N 860 290 860 310 {}
C {devices/lab_pin.sym} 860 310 0 0 {name=l6_1 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1240 260 0 0 {name=ring2_n W=3 L=0.5 mult=1 nrd=0.0466666666667 nrs=0.0466666666667 ad=0.87 as=0.87 pd=6.58 ps=6.58}
N 1260 230 1260 210 {}
C {devices/lab_pin.sym} 1260 210 0 0 {name=l7_0 lab=r2}
N 1220 260 1190 260 {}
C {devices/lab_pin.sym} 1190 260 0 0 {name=l7_1 lab=r1}
N 1260 290 1260 310 {}
C {devices/lab_pin.sym} 1260 310 0 0 {name=l7_2 lab=vlo}
N 1260 260 1305 260 {}
C {devices/lab_pin.sym} 1305 260 0 1 {name=l7_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 440 0 0 {name=ring2_p W=6 L=0.5 mult=1 nrd=0.0233333333333 nrs=0.0233333333333 ad=1.74 as=1.74 pd=12.58 ps=12.58}
N 120 470 120 490 {}
C {devices/lab_pin.sym} 120 490 0 0 {name=l8_0 lab=r2}
N 80 440 50 440 {}
C {devices/lab_pin.sym} 50 440 0 0 {name=l8_1 lab=r1}
N 120 410 120 390 {}
C {devices/lab_pin.sym} 120 390 0 0 {name=l8_2 lab=vhi}
N 120 440 165 440 {}
C {devices/lab_pin.sym} 165 440 0 1 {name=l8_3 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 480 440 0 0 {name=rload2 W=32 L=32 MF=1}
N 480 410 480 390 {}
C {devices/lab_pin.sym} 480 390 0 0 {name=l9_0 lab=r2}
N 480 470 480 490 {}
C {devices/lab_pin.sym} 480 490 0 0 {name=l9_1 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 860 440 0 0 {name=ring3_n W=3 L=0.5 mult=1 nrd=0.0466666666667 nrs=0.0466666666667 ad=0.87 as=0.87 pd=6.58 ps=6.58}
N 880 410 880 390 {}
C {devices/lab_pin.sym} 880 390 0 0 {name=l10_0 lab=r3}
N 840 440 810 440 {}
C {devices/lab_pin.sym} 810 440 0 0 {name=l10_1 lab=r2}
N 880 470 880 490 {}
C {devices/lab_pin.sym} 880 490 0 0 {name=l10_2 lab=vlo}
N 880 440 925 440 {}
C {devices/lab_pin.sym} 925 440 0 1 {name=l10_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 440 0 0 {name=ring3_p W=6 L=0.5 mult=1 nrd=0.0233333333333 nrs=0.0233333333333 ad=1.74 as=1.74 pd=12.58 ps=12.58}
N 1260 470 1260 490 {}
C {devices/lab_pin.sym} 1260 490 0 0 {name=l11_0 lab=r3}
N 1220 440 1190 440 {}
C {devices/lab_pin.sym} 1190 440 0 0 {name=l11_1 lab=r2}
N 1260 410 1260 390 {}
C {devices/lab_pin.sym} 1260 390 0 0 {name=l11_2 lab=vhi}
N 1260 440 1305 440 {}
C {devices/lab_pin.sym} 1305 440 0 1 {name=l11_3 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 100 620 0 0 {name=rload3 W=32 L=32 MF=1}
N 100 590 100 570 {}
C {devices/lab_pin.sym} 100 570 0 0 {name=l12_0 lab=r3}
N 100 650 100 670 {}
C {devices/lab_pin.sym} 100 670 0 0 {name=l12_1 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 480 620 0 0 {name=ring4_n W=3 L=0.5 mult=1 nrd=0.0466666666667 nrs=0.0466666666667 ad=0.87 as=0.87 pd=6.58 ps=6.58}
N 500 590 500 570 {}
C {devices/lab_pin.sym} 500 570 0 0 {name=l13_0 lab=ring3}
N 460 620 430 620 {}
C {devices/lab_pin.sym} 430 620 0 0 {name=l13_1 lab=r3}
N 500 650 500 670 {}
C {devices/lab_pin.sym} 500 670 0 0 {name=l13_2 lab=vlo}
N 500 620 545 620 {}
C {devices/lab_pin.sym} 545 620 0 1 {name=l13_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 860 620 0 0 {name=ring4_p W=6 L=0.5 mult=1 nrd=0.0233333333333 nrs=0.0233333333333 ad=1.74 as=1.74 pd=12.58 ps=12.58}
N 880 650 880 670 {}
C {devices/lab_pin.sym} 880 670 0 0 {name=l14_0 lab=ring3}
N 840 620 810 620 {}
C {devices/lab_pin.sym} 810 620 0 0 {name=l14_1 lab=r3}
N 880 590 880 570 {}
C {devices/lab_pin.sym} 880 570 0 0 {name=l14_2 lab=vhi}
N 880 620 925 620 {}
C {devices/lab_pin.sym} 925 620 0 1 {name=l14_3 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1240 620 0 0 {name=rload4 W=32 L=32 MF=1}
N 1240 590 1240 570 {}
C {devices/lab_pin.sym} 1240 570 0 0 {name=l15_0 lab=ring3}
N 1240 650 1240 670 {}
C {devices/lab_pin.sym} 1240 670 0 0 {name=l15_1 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 800 0 0 {name=auxbuf_n W=5 L=0.5 mult=1 nrd=0.028 nrs=0.028 ad=1.45 as=1.45 pd=10.58 ps=10.58}
N 120 770 120 750 {}
C {devices/lab_pin.sym} 120 750 0 0 {name=l16_0 lab=auxb}
N 80 800 50 800 {}
C {devices/lab_pin.sym} 50 800 0 0 {name=l16_1 lab=ring0}
N 120 830 120 850 {}
C {devices/lab_pin.sym} 120 850 0 0 {name=l16_2 lab=vlo}
N 120 800 165 800 {}
C {devices/lab_pin.sym} 165 800 0 1 {name=l16_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 800 0 0 {name=auxbuf_p W=10 L=0.5 mult=1 nrd=0.014 nrs=0.014 ad=2.9 as=2.9 pd=20.58 ps=20.58}
N 500 830 500 850 {}
C {devices/lab_pin.sym} 500 850 0 0 {name=l17_0 lab=auxb}
N 460 800 430 800 {}
C {devices/lab_pin.sym} 430 800 0 0 {name=l17_1 lab=ring0}
N 500 770 500 750 {}
C {devices/lab_pin.sym} 500 750 0 0 {name=l17_2 lab=vhi}
N 500 800 545 800 {}
C {devices/lab_pin.sym} 545 800 0 1 {name=l17_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 860 800 0 0 {name=period2_n W=3 L=0.5 mult=1 nrd=0.0466666666667 nrs=0.0466666666667 ad=0.87 as=0.87 pd=6.58 ps=6.58}
N 880 770 880 750 {}
C {devices/lab_pin.sym} 880 750 0 0 {name=l18_0 lab=r2b}
N 840 800 810 800 {}
C {devices/lab_pin.sym} 810 800 0 0 {name=l18_1 lab=r2}
N 880 830 880 850 {}
C {devices/lab_pin.sym} 880 850 0 0 {name=l18_2 lab=vlo}
N 880 800 925 800 {}
C {devices/lab_pin.sym} 925 800 0 1 {name=l18_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 800 0 0 {name=period2_p W=6 L=0.5 mult=1 nrd=0.0233333333333 nrs=0.0233333333333 ad=1.74 as=1.74 pd=12.58 ps=12.58}
N 1260 830 1260 850 {}
C {devices/lab_pin.sym} 1260 850 0 0 {name=l19_0 lab=r2b}
N 1220 800 1190 800 {}
C {devices/lab_pin.sym} 1190 800 0 0 {name=l19_1 lab=r2}
N 1260 770 1260 750 {}
C {devices/lab_pin.sym} 1260 750 0 0 {name=l19_2 lab=vhi}
N 1260 800 1305 800 {}
C {devices/lab_pin.sym} 1305 800 0 1 {name=l19_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 980 0 0 {name=period4_n W=3 L=0.5 mult=1 nrd=0.0466666666667 nrs=0.0466666666667 ad=0.87 as=0.87 pd=6.58 ps=6.58}
N 120 950 120 930 {}
C {devices/lab_pin.sym} 120 930 0 0 {name=l20_0 lab=r4b}
N 80 980 50 980 {}
C {devices/lab_pin.sym} 50 980 0 0 {name=l20_1 lab=ring3}
N 120 1010 120 1030 {}
C {devices/lab_pin.sym} 120 1030 0 0 {name=l20_2 lab=vlo}
N 120 980 165 980 {}
C {devices/lab_pin.sym} 165 980 0 1 {name=l20_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 980 0 0 {name=period4_p W=6 L=0.5 mult=1 nrd=0.0233333333333 nrs=0.0233333333333 ad=1.74 as=1.74 pd=12.58 ps=12.58}
N 500 1010 500 1030 {}
C {devices/lab_pin.sym} 500 1030 0 0 {name=l21_0 lab=r4b}
N 460 980 430 980 {}
C {devices/lab_pin.sym} 430 980 0 0 {name=l21_1 lab=ring3}
N 500 950 500 930 {}
C {devices/lab_pin.sym} 500 930 0 0 {name=l21_2 lab=vhi}
N 500 980 545 980 {}
C {devices/lab_pin.sym} 545 980 0 1 {name=l21_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 860 980 0 0 {name=recta_na W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 880 950 880 930 {}
C {devices/lab_pin.sym} 880 930 0 0 {name=l22_0 lab=pulse1b}
N 840 980 810 980 {}
C {devices/lab_pin.sym} 810 980 0 0 {name=l22_1 lab=r2}
N 880 1010 880 1030 {}
C {devices/lab_pin.sym} 880 1030 0 0 {name=l22_2 lab=recta_mid}
N 880 980 925 980 {}
C {devices/lab_pin.sym} 925 980 0 1 {name=l22_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1240 980 0 0 {name=recta_nb W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 1260 950 1260 930 {}
C {devices/lab_pin.sym} 1260 930 0 0 {name=l23_0 lab=recta_mid}
N 1220 980 1190 980 {}
C {devices/lab_pin.sym} 1190 980 0 0 {name=l23_1 lab=r4b}
N 1260 1010 1260 1030 {}
C {devices/lab_pin.sym} 1260 1030 0 0 {name=l23_2 lab=vlo}
N 1260 980 1305 980 {}
C {devices/lab_pin.sym} 1305 980 0 1 {name=l23_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 1160 0 0 {name=recta_pa W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 120 1190 120 1210 {}
C {devices/lab_pin.sym} 120 1210 0 0 {name=l24_0 lab=pulse1b}
N 80 1160 50 1160 {}
C {devices/lab_pin.sym} 50 1160 0 0 {name=l24_1 lab=r2}
N 120 1130 120 1110 {}
C {devices/lab_pin.sym} 120 1110 0 0 {name=l24_2 lab=vhi}
N 120 1160 165 1160 {}
C {devices/lab_pin.sym} 165 1160 0 1 {name=l24_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 1160 0 0 {name=recta_pb W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 500 1190 500 1210 {}
C {devices/lab_pin.sym} 500 1210 0 0 {name=l25_0 lab=pulse1b}
N 460 1160 430 1160 {}
C {devices/lab_pin.sym} 430 1160 0 0 {name=l25_1 lab=r4b}
N 500 1130 500 1110 {}
C {devices/lab_pin.sym} 500 1110 0 0 {name=l25_2 lab=vhi}
N 500 1160 545 1160 {}
C {devices/lab_pin.sym} 545 1160 0 1 {name=l25_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 860 1160 0 0 {name=rectb_na W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 880 1130 880 1110 {}
C {devices/lab_pin.sym} 880 1110 0 0 {name=l26_0 lab=pulse2b}
N 840 1160 810 1160 {}
C {devices/lab_pin.sym} 810 1160 0 0 {name=l26_1 lab=r2b}
N 880 1190 880 1210 {}
C {devices/lab_pin.sym} 880 1210 0 0 {name=l26_2 lab=rectb_mid}
N 880 1160 925 1160 {}
C {devices/lab_pin.sym} 925 1160 0 1 {name=l26_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1240 1160 0 0 {name=rectb_nb W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 1260 1130 1260 1110 {}
C {devices/lab_pin.sym} 1260 1110 0 0 {name=l27_0 lab=rectb_mid}
N 1220 1160 1190 1160 {}
C {devices/lab_pin.sym} 1190 1160 0 0 {name=l27_1 lab=ring3}
N 1260 1190 1260 1210 {}
C {devices/lab_pin.sym} 1260 1210 0 0 {name=l27_2 lab=vlo}
N 1260 1160 1305 1160 {}
C {devices/lab_pin.sym} 1305 1160 0 1 {name=l27_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 1340 0 0 {name=rectb_pa W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 120 1370 120 1390 {}
C {devices/lab_pin.sym} 120 1390 0 0 {name=l28_0 lab=pulse2b}
N 80 1340 50 1340 {}
C {devices/lab_pin.sym} 50 1340 0 0 {name=l28_1 lab=r2b}
N 120 1310 120 1290 {}
C {devices/lab_pin.sym} 120 1290 0 0 {name=l28_2 lab=vhi}
N 120 1340 165 1340 {}
C {devices/lab_pin.sym} 165 1340 0 1 {name=l28_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 1340 0 0 {name=rectb_pb W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 500 1370 500 1390 {}
C {devices/lab_pin.sym} 500 1390 0 0 {name=l29_0 lab=pulse2b}
N 460 1340 430 1340 {}
C {devices/lab_pin.sym} 430 1340 0 0 {name=l29_1 lab=ring3}
N 500 1310 500 1290 {}
C {devices/lab_pin.sym} 500 1290 0 0 {name=l29_2 lab=vhi}
N 500 1340 545 1340 {}
C {devices/lab_pin.sym} 545 1340 0 1 {name=l29_3 lab=vin}
