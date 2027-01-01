v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Bootstrapped NMOS well supply} 0 -220 0 0 0.65 0.65 {}
C {devices/iopin.sym} 0 -160 0 0 {name=p0 lab=vin}
C {devices/iopin.sym} 100 -160 0 0 {name=p1 lab=vss}
C {devices/iopin.sym} 200 -160 0 0 {name=p2 lab=out}
C {devices/iopin.sym} 300 -160 0 0 {name=p3 lab=ring0}
C {devices/iopin.sym} 400 -160 0 0 {name=p4 lab=auxb}
C {devices/iopin.sym} 500 -160 0 0 {name=p5 lab=pulse1b}
C {devices/iopin.sym} 600 -160 0 0 {name=p6 lab=pulse2b}
C {devices/iopin.sym} 700 -160 0 0 {name=p7 lab=auxrail}
C {devices/iopin.sym} 0 -130 0 0 {name=p8 lab=well}
C {devices/iopin.sym} 100 -130 0 0 {name=p9 lab=en}
C {devices/iopin.sym} 200 -130 0 0 {name=p10 lab=enable_ready}
C {devices/iopin.sym} 300 -130 0 0 {name=p11 lab=vhi}
C {devices/iopin.sym} 400 -130 0 0 {name=p12 lab=vlo}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 80 0 0 {name=auxphi_n W=12 L=0.5 mult=12 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.48 as=3.48 pd=24.58 ps=24.58}
N 120 50 120 30 {}
C {devices/lab_pin.sym} 120 30 0 0 {name=l0_0 lab=auxphi}
N 80 80 50 80 {}
C {devices/lab_pin.sym} 50 80 0 0 {name=l0_1 lab=clock_phi}
N 120 110 120 130 {}
C {devices/lab_pin.sym} 120 130 0 0 {name=l0_2 lab=vlo}
N 120 80 165 80 {}
C {devices/lab_pin.sym} 165 80 0 1 {name=l0_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 80 0 0 {name=auxphi_p W=24 L=0.5 mult=12 nrd=0.00583333333333 nrs=0.00583333333333 ad=6.96 as=6.96 pd=48.58 ps=48.58}
N 500 110 500 130 {}
C {devices/lab_pin.sym} 500 130 0 0 {name=l1_0 lab=auxphi}
N 460 80 430 80 {}
C {devices/lab_pin.sym} 430 80 0 0 {name=l1_1 lab=clock_phi}
N 500 50 500 30 {}
C {devices/lab_pin.sym} 500 30 0 0 {name=l1_2 lab=auxrail}
N 500 80 545 80 {}
C {devices/lab_pin.sym} 545 80 0 1 {name=l1_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 860 80 0 0 {name=auxbar_n W=12 L=0.5 mult=12 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.48 as=3.48 pd=24.58 ps=24.58}
N 880 50 880 30 {}
C {devices/lab_pin.sym} 880 30 0 0 {name=l2_0 lab=auxbar}
N 840 80 810 80 {}
C {devices/lab_pin.sym} 810 80 0 0 {name=l2_1 lab=clock_bar}
N 880 110 880 130 {}
C {devices/lab_pin.sym} 880 130 0 0 {name=l2_2 lab=vlo}
N 880 80 925 80 {}
C {devices/lab_pin.sym} 925 80 0 1 {name=l2_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 80 0 0 {name=auxbar_p W=24 L=0.5 mult=12 nrd=0.00583333333333 nrs=0.00583333333333 ad=6.96 as=6.96 pd=48.58 ps=48.58}
N 1260 110 1260 130 {}
C {devices/lab_pin.sym} 1260 130 0 0 {name=l3_0 lab=auxbar}
N 1220 80 1190 80 {}
C {devices/lab_pin.sym} 1190 80 0 0 {name=l3_1 lab=clock_bar}
N 1260 50 1260 30 {}
C {devices/lab_pin.sym} 1260 30 0 0 {name=l3_2 lab=auxrail}
N 1260 80 1305 80 {}
C {devices/lab_pin.sym} 1305 80 0 1 {name=l3_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 260 0 0 {name=axchg1 W=25 L=0.5 mult=3 nrd=0.0056 nrs=0.0056 ad=7.25 as=7.25 pd=50.58 ps=50.58}
N 120 230 120 210 {}
C {devices/lab_pin.sym} 120 210 0 0 {name=l4_0 lab=ax1}
N 80 260 50 260 {}
C {devices/lab_pin.sym} 50 260 0 0 {name=l4_1 lab=ax2}
N 120 290 120 310 {}
C {devices/lab_pin.sym} 120 310 0 0 {name=l4_2 lab=vin}
N 120 260 165 260 {}
C {devices/lab_pin.sym} 165 260 0 1 {name=l4_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 480 260 0 0 {name=axchg2 W=25 L=0.5 mult=3 nrd=0.0056 nrs=0.0056 ad=7.25 as=7.25 pd=50.58 ps=50.58}
N 500 230 500 210 {}
C {devices/lab_pin.sym} 500 210 0 0 {name=l5_0 lab=ax2}
N 460 260 430 260 {}
C {devices/lab_pin.sym} 430 260 0 0 {name=l5_1 lab=ax1}
N 500 290 500 310 {}
C {devices/lab_pin.sym} 500 310 0 0 {name=l5_2 lab=vin}
N 500 260 545 260 {}
C {devices/lab_pin.sym} 545 260 0 1 {name=l5_3 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 860 260 0 0 {name=ax1 W=50 L=50 MF=12}
N 860 230 860 210 {}
C {devices/lab_pin.sym} 860 210 0 0 {name=l6_0 lab=ax1}
N 860 290 860 310 {}
C {devices/lab_pin.sym} 860 310 0 0 {name=l6_1 lab=auxphi}
C {devices/capa.sym} 1240 260 0 0 {name=cax1_bottom value=0.48276p}
N 1240 230 1240 210 {}
C {devices/lab_pin.sym} 1240 210 0 0 {name=l7_0 lab=auxphi}
N 1240 290 1240 310 {}
C {devices/lab_pin.sym} 1240 310 0 0 {name=l7_1 lab=vss}
C {devices/capa.sym} 100 440 0 0 {name=cax1_top value=0.6p}
N 100 410 100 390 {}
C {devices/lab_pin.sym} 100 390 0 0 {name=l8_0 lab=ax1}
N 100 470 100 490 {}
C {devices/lab_pin.sym} 100 490 0 0 {name=l8_1 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 480 440 0 0 {name=axpre1 W=10 L=0.5 mult=1 nrd=0.014 nrs=0.014 ad=2.9 as=2.9 pd=20.58 ps=20.58}
N 500 410 500 390 {}
C {devices/lab_pin.sym} 500 390 0 0 {name=l9_0 lab=vin}
N 460 440 430 440 {}
C {devices/lab_pin.sym} 430 440 0 0 {name=l9_1 lab=vin}
N 500 470 500 490 {}
C {devices/lab_pin.sym} 500 490 0 0 {name=l9_2 lab=ax1}
N 500 440 545 440 {}
C {devices/lab_pin.sym} 545 440 0 1 {name=l9_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 860 440 0 0 {name=axfer1 W=25 L=0.5 mult=4 nrd=0.0056 nrs=0.0056 ad=7.25 as=7.25 pd=50.58 ps=50.58}
N 880 410 880 390 {}
C {devices/lab_pin.sym} 880 390 0 0 {name=l10_0 lab=ax1}
N 840 440 810 440 {}
C {devices/lab_pin.sym} 810 440 0 0 {name=l10_1 lab=ag1}
N 880 470 880 490 {}
C {devices/lab_pin.sym} 880 490 0 0 {name=l10_2 lab=well}
N 880 440 925 440 {}
C {devices/lab_pin.sym} 925 440 0 1 {name=l10_3 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 1240 440 0 0 {name=agbias1 W=2 L=337.58 mult=1}
N 1240 470 1240 490 {}
C {devices/lab_pin.sym} 1240 490 0 0 {name=l11_0 lab=feed}
N 1240 410 1240 390 {}
C {devices/lab_pin.sym} 1240 390 0 0 {name=l11_1 lab=ag1}
N 1220 440 1190 440 {}
C {devices/lab_pin.sym} 1190 440 0 0 {name=l11_2 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 620 0 0 {name=auxgate1_n W=15 L=0.5 mult=3 nrd=0.00933333333333 nrs=0.00933333333333 ad=4.35 as=4.35 pd=30.58 ps=30.58}
N 120 590 120 570 {}
C {devices/lab_pin.sym} 120 570 0 0 {name=l12_0 lab=gx1}
N 80 620 50 620 {}
C {devices/lab_pin.sym} 50 620 0 0 {name=l12_1 lab=pulse1b}
N 120 650 120 670 {}
C {devices/lab_pin.sym} 120 670 0 0 {name=l12_2 lab=vlo}
N 120 620 165 620 {}
C {devices/lab_pin.sym} 165 620 0 1 {name=l12_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 620 0 0 {name=auxgate1_p W=25 L=0.5 mult=3 nrd=0.0056 nrs=0.0056 ad=7.25 as=7.25 pd=50.58 ps=50.58}
N 500 650 500 670 {}
C {devices/lab_pin.sym} 500 670 0 0 {name=l13_0 lab=gx1}
N 460 620 430 620 {}
C {devices/lab_pin.sym} 430 620 0 0 {name=l13_1 lab=pulse1b}
N 500 590 500 570 {}
C {devices/lab_pin.sym} 500 570 0 0 {name=l13_2 lab=vhi}
N 500 620 545 620 {}
C {devices/lab_pin.sym} 545 620 0 1 {name=l13_3 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 860 620 0 0 {name=ag1 W=40 L=40 MF=2}
N 860 590 860 570 {}
C {devices/lab_pin.sym} 860 570 0 0 {name=l14_0 lab=ag1}
N 860 650 860 670 {}
C {devices/lab_pin.sym} 860 670 0 0 {name=l14_1 lab=gx1}
C {devices/capa.sym} 1240 620 0 0 {name=cag1_bottom value=0.0514944p}
N 1240 590 1240 570 {}
C {devices/lab_pin.sym} 1240 570 0 0 {name=l15_0 lab=gx1}
N 1240 650 1240 670 {}
C {devices/lab_pin.sym} 1240 670 0 0 {name=l15_1 lab=vss}
C {devices/capa.sym} 100 800 0 0 {name=cag1_top value=0.064p}
N 100 770 100 750 {}
C {devices/lab_pin.sym} 100 750 0 0 {name=l16_0 lab=ag1}
N 100 830 100 850 {}
C {devices/lab_pin.sym} 100 850 0 0 {name=l16_1 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 480 800 0 0 {name=ax2 W=50 L=50 MF=12}
N 480 770 480 750 {}
C {devices/lab_pin.sym} 480 750 0 0 {name=l17_0 lab=ax2}
N 480 830 480 850 {}
C {devices/lab_pin.sym} 480 850 0 0 {name=l17_1 lab=auxbar}
C {devices/capa.sym} 860 800 0 0 {name=cax2_bottom value=0.48276p}
N 860 770 860 750 {}
C {devices/lab_pin.sym} 860 750 0 0 {name=l18_0 lab=auxbar}
N 860 830 860 850 {}
C {devices/lab_pin.sym} 860 850 0 0 {name=l18_1 lab=vss}
C {devices/capa.sym} 1240 800 0 0 {name=cax2_top value=0.6p}
N 1240 770 1240 750 {}
C {devices/lab_pin.sym} 1240 750 0 0 {name=l19_0 lab=ax2}
N 1240 830 1240 850 {}
C {devices/lab_pin.sym} 1240 850 0 0 {name=l19_1 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 980 0 0 {name=axpre2 W=10 L=0.5 mult=1 nrd=0.014 nrs=0.014 ad=2.9 as=2.9 pd=20.58 ps=20.58}
N 120 950 120 930 {}
C {devices/lab_pin.sym} 120 930 0 0 {name=l20_0 lab=vin}
N 80 980 50 980 {}
C {devices/lab_pin.sym} 50 980 0 0 {name=l20_1 lab=vin}
N 120 1010 120 1030 {}
C {devices/lab_pin.sym} 120 1030 0 0 {name=l20_2 lab=ax2}
N 120 980 165 980 {}
C {devices/lab_pin.sym} 165 980 0 1 {name=l20_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 480 980 0 0 {name=axfer2 W=25 L=0.5 mult=4 nrd=0.0056 nrs=0.0056 ad=7.25 as=7.25 pd=50.58 ps=50.58}
N 500 950 500 930 {}
C {devices/lab_pin.sym} 500 930 0 0 {name=l21_0 lab=ax2}
N 460 980 430 980 {}
C {devices/lab_pin.sym} 430 980 0 0 {name=l21_1 lab=ag2}
N 500 1010 500 1030 {}
C {devices/lab_pin.sym} 500 1030 0 0 {name=l21_2 lab=well}
N 500 980 545 980 {}
C {devices/lab_pin.sym} 545 980 0 1 {name=l21_3 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 860 980 0 0 {name=agbias2 W=2 L=337.58 mult=1}
N 860 1010 860 1030 {}
C {devices/lab_pin.sym} 860 1030 0 0 {name=l22_0 lab=feed}
N 860 950 860 930 {}
C {devices/lab_pin.sym} 860 930 0 0 {name=l22_1 lab=ag2}
N 840 980 810 980 {}
C {devices/lab_pin.sym} 810 980 0 0 {name=l22_2 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1240 980 0 0 {name=auxgate2_n W=15 L=0.5 mult=3 nrd=0.00933333333333 nrs=0.00933333333333 ad=4.35 as=4.35 pd=30.58 ps=30.58}
N 1260 950 1260 930 {}
C {devices/lab_pin.sym} 1260 930 0 0 {name=l23_0 lab=gx2}
N 1220 980 1190 980 {}
C {devices/lab_pin.sym} 1190 980 0 0 {name=l23_1 lab=pulse2b}
N 1260 1010 1260 1030 {}
C {devices/lab_pin.sym} 1260 1030 0 0 {name=l23_2 lab=vlo}
N 1260 980 1305 980 {}
C {devices/lab_pin.sym} 1305 980 0 1 {name=l23_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 1160 0 0 {name=auxgate2_p W=25 L=0.5 mult=3 nrd=0.0056 nrs=0.0056 ad=7.25 as=7.25 pd=50.58 ps=50.58}
N 120 1190 120 1210 {}
C {devices/lab_pin.sym} 120 1210 0 0 {name=l24_0 lab=gx2}
N 80 1160 50 1160 {}
C {devices/lab_pin.sym} 50 1160 0 0 {name=l24_1 lab=pulse2b}
N 120 1130 120 1110 {}
C {devices/lab_pin.sym} 120 1110 0 0 {name=l24_2 lab=vhi}
N 120 1160 165 1160 {}
C {devices/lab_pin.sym} 165 1160 0 1 {name=l24_3 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 480 1160 0 0 {name=ag2 W=40 L=40 MF=2}
N 480 1130 480 1110 {}
C {devices/lab_pin.sym} 480 1110 0 0 {name=l25_0 lab=ag2}
N 480 1190 480 1210 {}
C {devices/lab_pin.sym} 480 1210 0 0 {name=l25_1 lab=gx2}
C {devices/capa.sym} 860 1160 0 0 {name=cag2_bottom value=0.0514944p}
N 860 1130 860 1110 {}
C {devices/lab_pin.sym} 860 1110 0 0 {name=l26_0 lab=gx2}
N 860 1190 860 1210 {}
C {devices/lab_pin.sym} 860 1210 0 0 {name=l26_1 lab=vss}
C {devices/capa.sym} 1240 1160 0 0 {name=cag2_top value=0.064p}
N 1240 1130 1240 1110 {}
C {devices/lab_pin.sym} 1240 1110 0 0 {name=l27_0 lab=ag2}
N 1240 1190 1240 1210 {}
C {devices/lab_pin.sym} 1240 1210 0 0 {name=l27_1 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 1340 0 0 {name=wellpre W=5 L=0.5 mult=1 nrd=0.028 nrs=0.028 ad=1.45 as=1.45 pd=10.58 ps=10.58}
N 120 1310 120 1290 {}
C {devices/lab_pin.sym} 120 1290 0 0 {name=l28_0 lab=vin}
N 80 1340 50 1340 {}
C {devices/lab_pin.sym} 50 1340 0 0 {name=l28_1 lab=vin}
N 120 1370 120 1390 {}
C {devices/lab_pin.sym} 120 1390 0 0 {name=l28_2 lab=well}
N 120 1340 165 1340 {}
C {devices/lab_pin.sym} 165 1340 0 1 {name=l28_3 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 480 1340 0 0 {name=hold W=2 L=121.97 mult=1}
N 480 1370 480 1390 {}
C {devices/lab_pin.sym} 480 1390 0 0 {name=l29_0 lab=out}
N 480 1310 480 1290 {}
C {devices/lab_pin.sym} 480 1290 0 0 {name=l29_1 lab=well}
N 460 1340 430 1340 {}
C {devices/lab_pin.sym} 430 1340 0 0 {name=l29_2 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 860 1340 0 0 {name=reservoir W=50 L=50 MF=60}
N 860 1310 860 1290 {}
C {devices/lab_pin.sym} 860 1290 0 0 {name=l30_0 lab=well}
N 860 1370 860 1390 {}
C {devices/lab_pin.sym} 860 1390 0 0 {name=l30_1 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 1340 0 0 {name=header W=8 L=0.5 mult=2 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 1260 1370 1260 1390 {}
C {devices/lab_pin.sym} 1260 1390 0 0 {name=l31_0 lab=feed}
N 1220 1340 1190 1340 {}
C {devices/lab_pin.sym} 1190 1340 0 0 {name=l31_1 lab=disable}
N 1260 1310 1260 1290 {}
C {devices/lab_pin.sym} 1260 1290 0 0 {name=l31_2 lab=well}
N 1260 1340 1305 1340 {}
C {devices/lab_pin.sym} 1305 1340 0 1 {name=l31_3 lab=well}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 1520 0 0 {name=bias_enable W=3 L=0.5 mult=1 nrd=0.0466666666667 nrs=0.0466666666667 ad=0.8699999999999999 as=0.8699999999999999 pd=6.58 ps=6.58}
N 120 1490 120 1470 {}
C {devices/lab_pin.sym} 120 1470 0 0 {name=l32_0 lab=disable}
N 80 1520 50 1520 {}
C {devices/lab_pin.sym} 50 1520 0 0 {name=l32_1 lab=en}
N 120 1550 120 1570 {}
C {devices/lab_pin.sym} 120 1570 0 0 {name=l32_2 lab=vss}
N 120 1520 165 1520 {}
C {devices/lab_pin.sym} 165 1520 0 1 {name=l32_3 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 480 1520 0 0 {name=bias_gate W=2 L=4900 mult=1}
N 480 1550 480 1570 {}
C {devices/lab_pin.sym} 480 1570 0 0 {name=l33_0 lab=disable}
N 480 1490 480 1470 {}
C {devices/lab_pin.sym} 480 1470 0 0 {name=l33_1 lab=well}
N 460 1520 430 1520 {}
C {devices/lab_pin.sym} 430 1520 0 0 {name=l33_2 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 860 1520 0 0 {name=feed_bleed W=2 L=615 mult=1}
N 860 1550 860 1570 {}
C {devices/lab_pin.sym} 860 1570 0 0 {name=l34_0 lab=feed}
N 860 1490 860 1470 {}
C {devices/lab_pin.sym} 860 1470 0 0 {name=l34_1 lab=vss}
N 840 1520 810 1520 {}
C {devices/lab_pin.sym} 810 1520 0 0 {name=l34_2 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1240 1520 0 0 {name=clock_phi_in W=12 L=0.5 mult=1 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.4799999999999995 as=3.4799999999999995 pd=24.58 ps=24.58}
N 1260 1490 1260 1470 {}
C {devices/lab_pin.sym} 1260 1470 0 0 {name=l35_0 lab=clock_phi}
N 1220 1520 1190 1520 {}
C {devices/lab_pin.sym} 1190 1520 0 0 {name=l35_1 lab=ring0}
N 1260 1550 1260 1570 {}
C {devices/lab_pin.sym} 1260 1570 0 0 {name=l35_2 lab=clock_phi_mid}
N 1260 1520 1305 1520 {}
C {devices/lab_pin.sym} 1305 1520 0 1 {name=l35_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 1700 0 0 {name=clock_phi_on W=12 L=0.5 mult=1 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.4799999999999995 as=3.4799999999999995 pd=24.58 ps=24.58}
N 120 1670 120 1650 {}
C {devices/lab_pin.sym} 120 1650 0 0 {name=l36_0 lab=clock_phi_mid}
N 80 1700 50 1700 {}
C {devices/lab_pin.sym} 50 1700 0 0 {name=l36_1 lab=enable_ready}
N 120 1730 120 1750 {}
C {devices/lab_pin.sym} 120 1750 0 0 {name=l36_2 lab=vlo}
N 120 1700 165 1700 {}
C {devices/lab_pin.sym} 165 1700 0 1 {name=l36_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 1700 0 0 {name=clock_phi_p W=12 L=0.5 mult=1 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.4799999999999995 as=3.4799999999999995 pd=24.58 ps=24.58}
N 500 1730 500 1750 {}
C {devices/lab_pin.sym} 500 1750 0 0 {name=l37_0 lab=clock_phi}
N 460 1700 430 1700 {}
C {devices/lab_pin.sym} 430 1700 0 0 {name=l37_1 lab=ring0}
N 500 1670 500 1650 {}
C {devices/lab_pin.sym} 500 1650 0 0 {name=l37_2 lab=vhi}
N 500 1700 545 1700 {}
C {devices/lab_pin.sym} 545 1700 0 1 {name=l37_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 860 1700 0 0 {name=clock_phi_idle W=12 L=0.5 mult=1 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.4799999999999995 as=3.4799999999999995 pd=24.58 ps=24.58}
N 880 1730 880 1750 {}
C {devices/lab_pin.sym} 880 1750 0 0 {name=l38_0 lab=clock_phi}
N 840 1700 810 1700 {}
C {devices/lab_pin.sym} 810 1700 0 0 {name=l38_1 lab=enable_ready}
N 880 1670 880 1650 {}
C {devices/lab_pin.sym} 880 1650 0 0 {name=l38_2 lab=vhi}
N 880 1700 925 1700 {}
C {devices/lab_pin.sym} 925 1700 0 1 {name=l38_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1240 1700 0 0 {name=clock_bar_in W=12 L=0.5 mult=1 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.4799999999999995 as=3.4799999999999995 pd=24.58 ps=24.58}
N 1260 1670 1260 1650 {}
C {devices/lab_pin.sym} 1260 1650 0 0 {name=l39_0 lab=clock_bar}
N 1220 1700 1190 1700 {}
C {devices/lab_pin.sym} 1190 1700 0 0 {name=l39_1 lab=auxb}
N 1260 1730 1260 1750 {}
C {devices/lab_pin.sym} 1260 1750 0 0 {name=l39_2 lab=clock_bar_mid}
N 1260 1700 1305 1700 {}
C {devices/lab_pin.sym} 1305 1700 0 1 {name=l39_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 1880 0 0 {name=clock_bar_on W=12 L=0.5 mult=1 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.4799999999999995 as=3.4799999999999995 pd=24.58 ps=24.58}
N 120 1850 120 1830 {}
C {devices/lab_pin.sym} 120 1830 0 0 {name=l40_0 lab=clock_bar_mid}
N 80 1880 50 1880 {}
C {devices/lab_pin.sym} 50 1880 0 0 {name=l40_1 lab=enable_ready}
N 120 1910 120 1930 {}
C {devices/lab_pin.sym} 120 1930 0 0 {name=l40_2 lab=vlo}
N 120 1880 165 1880 {}
C {devices/lab_pin.sym} 165 1880 0 1 {name=l40_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 1880 0 0 {name=clock_bar_p W=12 L=0.5 mult=1 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.4799999999999995 as=3.4799999999999995 pd=24.58 ps=24.58}
N 500 1910 500 1930 {}
C {devices/lab_pin.sym} 500 1930 0 0 {name=l41_0 lab=clock_bar}
N 460 1880 430 1880 {}
C {devices/lab_pin.sym} 430 1880 0 0 {name=l41_1 lab=auxb}
N 500 1850 500 1830 {}
C {devices/lab_pin.sym} 500 1830 0 0 {name=l41_2 lab=vhi}
N 500 1880 545 1880 {}
C {devices/lab_pin.sym} 545 1880 0 1 {name=l41_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 860 1880 0 0 {name=clock_bar_idle W=12 L=0.5 mult=1 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.4799999999999995 as=3.4799999999999995 pd=24.58 ps=24.58}
N 880 1910 880 1930 {}
C {devices/lab_pin.sym} 880 1930 0 0 {name=l42_0 lab=clock_bar}
N 840 1880 810 1880 {}
C {devices/lab_pin.sym} 810 1880 0 0 {name=l42_1 lab=enable_ready}
N 880 1850 880 1830 {}
C {devices/lab_pin.sym} 880 1830 0 0 {name=l42_2 lab=vhi}
N 880 1880 925 1880 {}
C {devices/lab_pin.sym} 925 1880 0 1 {name=l42_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 1880 0 0 {name=lift_p W=12 L=0.5 mult=1 nrd=0.0116666666667 nrs=0.0116666666667 ad=3.4799999999999995 as=3.4799999999999995 pd=24.58 ps=24.58}
N 1260 1910 1260 1930 {}
C {devices/lab_pin.sym} 1260 1930 0 0 {name=l43_0 lab=lift}
N 1220 1880 1190 1880 {}
C {devices/lab_pin.sym} 1190 1880 0 0 {name=l43_1 lab=gate_lift}
N 1260 1850 1260 1830 {}
C {devices/lab_pin.sym} 1260 1830 0 0 {name=l43_2 lab=vhi}
N 1260 1880 1305 1880 {}
C {devices/lab_pin.sym} 1305 1880 0 1 {name=l43_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 2060 0 0 {name=lift_n W=1 L=8 mult=1 nrd=0.14 nrs=0.14 ad=0.29 as=0.29 pd=2.58 ps=2.58}
N 120 2030 120 2010 {}
C {devices/lab_pin.sym} 120 2010 0 0 {name=l44_0 lab=lift}
N 80 2060 50 2060 {}
C {devices/lab_pin.sym} 50 2060 0 0 {name=l44_1 lab=gate_lift}
N 120 2090 120 2110 {}
C {devices/lab_pin.sym} 120 2110 0 0 {name=l44_2 lab=vss}
N 120 2060 165 2060 {}
C {devices/lab_pin.sym} 165 2060 0 1 {name=l44_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 2060 0 0 {name=inv_en_p W=4 L=0.5 mult=1 nrd=0.035 nrs=0.035 ad=1.16 as=1.16 pd=8.58 ps=8.58}
N 500 2090 500 2110 {}
C {devices/lab_pin.sym} 500 2110 0 0 {name=l45_0 lab=gate_lift}
N 460 2060 430 2060 {}
C {devices/lab_pin.sym} 430 2060 0 0 {name=l45_1 lab=en}
N 500 2030 500 2010 {}
C {devices/lab_pin.sym} 500 2010 0 0 {name=l45_2 lab=vhi}
N 500 2060 545 2060 {}
C {devices/lab_pin.sym} 545 2060 0 1 {name=l45_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 860 2060 0 0 {name=inv_en_n W=2 L=0.5 mult=1 nrd=0.07 nrs=0.07 ad=0.58 as=0.58 pd=4.58 ps=4.58}
N 880 2030 880 2010 {}
C {devices/lab_pin.sym} 880 2010 0 0 {name=l46_0 lab=gate_lift}
N 840 2060 810 2060 {}
C {devices/lab_pin.sym} 810 2060 0 0 {name=l46_1 lab=en}
N 880 2090 880 2110 {}
C {devices/lab_pin.sym} 880 2110 0 0 {name=l46_2 lab=vlo}
N 880 2060 925 2060 {}
C {devices/lab_pin.sym} 925 2060 0 1 {name=l46_3 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1240 2060 0 0 {name=liftcap W=50 L=50 MF=10}
N 1240 2030 1240 2010 {}
C {devices/lab_pin.sym} 1240 2010 0 0 {name=l47_0 lab=well}
N 1240 2090 1240 2110 {}
C {devices/lab_pin.sym} 1240 2110 0 0 {name=l47_1 lab=lift}
C {devices/capa.sym} 100 2240 0 0 {name=clift_bottom value=0.4023p}
N 100 2210 100 2190 {}
C {devices/lab_pin.sym} 100 2190 0 0 {name=l48_0 lab=lift}
N 100 2270 100 2290 {}
C {devices/lab_pin.sym} 100 2290 0 0 {name=l48_1 lab=vss}
C {devices/capa.sym} 480 2240 0 0 {name=clift_top value=0.5p}
N 480 2210 480 2190 {}
C {devices/lab_pin.sym} 480 2190 0 0 {name=l49_0 lab=well}
N 480 2270 480 2290 {}
C {devices/lab_pin.sym} 480 2290 0 0 {name=l49_1 lab=vss}
