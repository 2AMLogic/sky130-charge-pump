v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Bias, feedback and startup interlock} 0 -220 0 0 0.65 0.65 {}
C {devices/iopin.sym} 0 -160 0 0 {name=p0 lab=vin}
C {devices/iopin.sym} 100 -160 0 0 {name=p1 lab=vss}
C {devices/iopin.sym} 200 -160 0 0 {name=p2 lab=out}
C {devices/iopin.sym} 300 -160 0 0 {name=p3 lab=en}
C {devices/iopin.sym} 400 -160 0 0 {name=p4 lab=ref}
C {devices/iopin.sym} 500 -160 0 0 {name=p5 lab=well}
C {devices/iopin.sym} 600 -160 0 0 {name=p6 lab=bias}
C {devices/iopin.sym} 700 -160 0 0 {name=p7 lab=run}
C {devices/iopin.sym} 0 -130 0 0 {name=p8 lab=stopped}
C {devices/iopin.sym} 100 -130 0 0 {name=p9 lab=wait}
C {devices/iopin.sym} 200 -130 0 0 {name=p10 lab=enable_ready}
C {devices/iopin.sym} 300 -130 0 0 {name=p11 lab=vhi}
C {devices/iopin.sym} 400 -130 0 0 {name=p12 lab=vlo}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 80 0 0 {name=divider_en W=25 L=0.5 mult=5 nrd=0.0056 nrs=0.0056 ad=7.25 as=7.25 pd=50.58 ps=50.58}
N 120 50 120 30 {}
C {devices/lab_pin.sym} 120 30 0 0 {name=l0_0 lab=foot}
N 80 80 50 80 {}
C {devices/lab_pin.sym} 50 80 0 0 {name=l0_1 lab=en}
N 120 110 120 130 {}
C {devices/lab_pin.sym} 120 130 0 0 {name=l0_2 lab=vss}
N 120 80 165 80 {}
C {devices/lab_pin.sym} 165 80 0 1 {name=l0_3 lab=vss}
C {cp_divider.sym} 600 80 0 0 {name=xfb}
N 460 50 430 50 {}
C {devices/lab_pin.sym} 430 50 0 0 {name=l1_0 lab=out}
N 460 80 430 80 {}
C {devices/lab_pin.sym} 430 80 0 0 {name=l1_1 lab=fb}
N 460 110 430 110 {}
C {devices/lab_pin.sym} 430 110 0 0 {name=l1_2 lab=trim}
N 740 50 785 50 {}
C {devices/lab_pin.sym} 785 50 0 1 {name=l1_3 lab=foot}
N 740 80 785 80 {}
C {devices/lab_pin.sym} 785 80 0 1 {name=l1_4 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1100 80 0 0 {name=hyst W=50 L=0.5 mult=1 nrd=0.0028 nrs=0.0028 ad=14.5 as=14.5 pd=100.58 ps=100.58}
N 1120 50 1120 30 {}
C {devices/lab_pin.sym} 1120 30 0 0 {name=l2_0 lab=trim}
N 1080 80 1050 80 {}
C {devices/lab_pin.sym} 1050 80 0 0 {name=l2_1 lab=need}
N 1120 110 1120 130 {}
C {devices/lab_pin.sym} 1120 130 0 0 {name=l2_2 lab=foot}
N 1120 80 1165 80 {}
C {devices/lab_pin.sym} 1165 80 0 1 {name=l2_3 lab=vss}
C {cp_comparator.sym} 100 370 0 0 {name=xcomp}
N -40 310 -70 310 {}
C {devices/lab_pin.sym} -70 310 0 0 {name=l3_0 lab=vin}
N -40 340 -70 340 {}
C {devices/lab_pin.sym} -70 340 0 0 {name=l3_1 lab=fb}
N -40 370 -70 370 {}
C {devices/lab_pin.sym} -70 370 0 0 {name=l3_2 lab=ref}
N -40 400 -70 400 {}
C {devices/lab_pin.sym} -70 400 0 0 {name=l3_3 lab=need}
N 240 310 285 310 {}
C {devices/lab_pin.sym} 285 310 0 1 {name=l3_4 lab=bias}
N 240 340 285 340 {}
C {devices/lab_pin.sym} 285 340 0 1 {name=l3_5 lab=vss}
N 240 370 285 370 {}
C {devices/lab_pin.sym} 285 370 0 1 {name=l3_6 lab=vhi}
N 240 400 285 400 {}
C {devices/lab_pin.sym} 285 400 0 1 {name=l3_7 lab=vlo}
C {sky130_fd_pr/res_high_po.sym} 600 370 0 0 {name=bias W=2 L=5543.03 mult=1}
N 600 400 600 420 {}
C {devices/lab_pin.sym} 600 420 0 0 {name=l4_0 lab=bias}
N 600 340 600 320 {}
C {devices/lab_pin.sym} 600 320 0 0 {name=l4_1 lab=tailbias}
N 580 370 550 370 {}
C {devices/lab_pin.sym} 550 370 0 0 {name=l4_2 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1100 370 0 0 {name=bias_en W=5 L=0.5 mult=1 nrd=0.028 nrs=0.028 ad=1.45 as=1.45 pd=10.58 ps=10.58}
N 1120 340 1120 320 {}
C {devices/lab_pin.sym} 1120 320 0 0 {name=l5_0 lab=tailbias}
N 1080 370 1050 370 {}
C {devices/lab_pin.sym} 1050 370 0 0 {name=l5_1 lab=en}
N 1120 400 1120 420 {}
C {devices/lab_pin.sym} 1120 420 0 0 {name=l5_2 lab=vlo}
N 1120 370 1165 370 {}
C {devices/lab_pin.sym} 1165 370 0 1 {name=l5_3 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 100 660 0 0 {name=start W=2 L=1107.62 mult=1}
N 100 690 100 710 {}
C {devices/lab_pin.sym} 100 710 0 0 {name=l6_0 lab=en}
N 100 630 100 610 {}
C {devices/lab_pin.sym} 100 610 0 0 {name=l6_1 lab=slow}
N 80 660 50 660 {}
C {devices/lab_pin.sym} 50 660 0 0 {name=l6_2 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 600 660 0 0 {name=start_cap W=40 L=40 MF=1}
N 600 630 600 610 {}
C {devices/lab_pin.sym} 600 610 0 0 {name=l7_0 lab=slow}
N 600 690 600 710 {}
C {devices/lab_pin.sym} 600 710 0 0 {name=l7_1 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1100 660 0 0 {name=delay1_n W=2 L=0.5 mult=1 nrd=0.07 nrs=0.07 ad=0.58 as=0.58 pd=4.58 ps=4.58}
N 1120 630 1120 610 {}
C {devices/lab_pin.sym} 1120 610 0 0 {name=l8_0 lab=wait}
N 1080 660 1050 660 {}
C {devices/lab_pin.sym} 1050 660 0 0 {name=l8_1 lab=slow}
N 1120 690 1120 710 {}
C {devices/lab_pin.sym} 1120 710 0 0 {name=l8_2 lab=vlo}
N 1120 660 1165 660 {}
C {devices/lab_pin.sym} 1165 660 0 1 {name=l8_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 950 0 0 {name=delay1_p W=4 L=0.5 mult=1 nrd=0.035 nrs=0.035 ad=1.16 as=1.16 pd=8.58 ps=8.58}
N 120 980 120 1000 {}
C {devices/lab_pin.sym} 120 1000 0 0 {name=l9_0 lab=wait}
N 80 950 50 950 {}
C {devices/lab_pin.sym} 50 950 0 0 {name=l9_1 lab=slow}
N 120 920 120 900 {}
C {devices/lab_pin.sym} 120 900 0 0 {name=l9_2 lab=vhi}
N 120 950 165 950 {}
C {devices/lab_pin.sym} 165 950 0 1 {name=l9_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 600 950 0 0 {name=delay2_n W=2 L=0.5 mult=1 nrd=0.07 nrs=0.07 ad=0.58 as=0.58 pd=4.58 ps=4.58}
N 620 920 620 900 {}
C {devices/lab_pin.sym} 620 900 0 0 {name=l10_0 lab=enable_ready}
N 580 950 550 950 {}
C {devices/lab_pin.sym} 550 950 0 0 {name=l10_1 lab=wait}
N 620 980 620 1000 {}
C {devices/lab_pin.sym} 620 1000 0 0 {name=l10_2 lab=vlo}
N 620 950 665 950 {}
C {devices/lab_pin.sym} 665 950 0 1 {name=l10_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1100 950 0 0 {name=delay2_p W=4 L=0.5 mult=1 nrd=0.035 nrs=0.035 ad=1.16 as=1.16 pd=8.58 ps=8.58}
N 1120 980 1120 1000 {}
C {devices/lab_pin.sym} 1120 1000 0 0 {name=l11_0 lab=enable_ready}
N 1080 950 1050 950 {}
C {devices/lab_pin.sym} 1050 950 0 0 {name=l11_1 lab=wait}
N 1120 920 1120 900 {}
C {devices/lab_pin.sym} 1120 900 0 0 {name=l11_2 lab=vhi}
N 1120 950 1165 950 {}
C {devices/lab_pin.sym} 1165 950 0 1 {name=l11_3 lab=vin}
C {sky130_fd_pr/res_high_po.sym} 100 1240 0 0 {name=welltop W=2 L=2062.46 mult=1}
N 100 1270 100 1290 {}
C {devices/lab_pin.sym} 100 1290 0 0 {name=l12_0 lab=well}
N 100 1210 100 1190 {}
C {devices/lab_pin.sym} 100 1190 0 0 {name=l12_1 lab=wbfb}
N 80 1240 50 1240 {}
C {devices/lab_pin.sym} 50 1240 0 0 {name=l12_2 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 600 1240 0 0 {name=wellbot W=2 L=614.793 mult=1}
N 600 1270 600 1290 {}
C {devices/lab_pin.sym} 600 1290 0 0 {name=l13_0 lab=wbfb}
N 600 1210 600 1190 {}
C {devices/lab_pin.sym} 600 1190 0 0 {name=l13_1 lab=foot}
N 580 1240 550 1240 {}
C {devices/lab_pin.sym} 550 1240 0 0 {name=l13_2 lab=vss}
C {cp_comparator.sym} 1100 1240 0 0 {name=xwellok}
N 960 1180 930 1180 {}
C {devices/lab_pin.sym} 930 1180 0 0 {name=l14_0 lab=vin}
N 960 1210 930 1210 {}
C {devices/lab_pin.sym} 930 1210 0 0 {name=l14_1 lab=ref}
N 960 1240 930 1240 {}
C {devices/lab_pin.sym} 930 1240 0 0 {name=l14_2 lab=wbfb}
N 960 1270 930 1270 {}
C {devices/lab_pin.sym} 930 1270 0 0 {name=l14_3 lab=well_ready}
N 1240 1180 1285 1180 {}
C {devices/lab_pin.sym} 1285 1180 0 1 {name=l14_4 lab=bias}
N 1240 1210 1285 1210 {}
C {devices/lab_pin.sym} 1285 1210 0 1 {name=l14_5 lab=vss}
N 1240 1240 1285 1240 {}
C {devices/lab_pin.sym} 1285 1240 0 1 {name=l14_6 lab=vhi}
N 1240 1270 1285 1270 {}
C {devices/lab_pin.sym} 1285 1270 0 1 {name=l14_7 lab=vlo}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 1530 0 0 {name=interlock_na W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 120 1500 120 1480 {}
C {devices/lab_pin.sym} 120 1480 0 0 {name=l15_0 lab=park}
N 80 1530 50 1530 {}
C {devices/lab_pin.sym} 50 1530 0 0 {name=l15_1 lab=enable_ready}
N 120 1560 120 1580 {}
C {devices/lab_pin.sym} 120 1580 0 0 {name=l15_2 lab=interlock_mid}
N 120 1530 165 1530 {}
C {devices/lab_pin.sym} 165 1530 0 1 {name=l15_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 600 1530 0 0 {name=interlock_nb W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 620 1500 620 1480 {}
C {devices/lab_pin.sym} 620 1480 0 0 {name=l16_0 lab=interlock_mid}
N 580 1530 550 1530 {}
C {devices/lab_pin.sym} 550 1530 0 0 {name=l16_1 lab=well_ready}
N 620 1560 620 1580 {}
C {devices/lab_pin.sym} 620 1580 0 0 {name=l16_2 lab=vlo}
N 620 1530 665 1530 {}
C {devices/lab_pin.sym} 665 1530 0 1 {name=l16_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1100 1530 0 0 {name=interlock_pa W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 1120 1560 1120 1580 {}
C {devices/lab_pin.sym} 1120 1580 0 0 {name=l17_0 lab=park}
N 1080 1530 1050 1530 {}
C {devices/lab_pin.sym} 1050 1530 0 0 {name=l17_1 lab=enable_ready}
N 1120 1500 1120 1480 {}
C {devices/lab_pin.sym} 1120 1480 0 0 {name=l17_2 lab=vhi}
N 1120 1530 1165 1530 {}
C {devices/lab_pin.sym} 1165 1530 0 1 {name=l17_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 1820 0 0 {name=interlock_pb W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 120 1850 120 1870 {}
C {devices/lab_pin.sym} 120 1870 0 0 {name=l18_0 lab=park}
N 80 1820 50 1820 {}
C {devices/lab_pin.sym} 50 1820 0 0 {name=l18_1 lab=well_ready}
N 120 1790 120 1770 {}
C {devices/lab_pin.sym} 120 1770 0 0 {name=l18_2 lab=vhi}
N 120 1820 165 1820 {}
C {devices/lab_pin.sym} 165 1820 0 1 {name=l18_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 600 1820 0 0 {name=unpark_n W=2 L=0.5 mult=1 nrd=0.07 nrs=0.07 ad=0.58 as=0.58 pd=4.58 ps=4.58}
N 620 1790 620 1770 {}
C {devices/lab_pin.sym} 620 1770 0 0 {name=l19_0 lab=go}
N 580 1820 550 1820 {}
C {devices/lab_pin.sym} 550 1820 0 0 {name=l19_1 lab=park}
N 620 1850 620 1870 {}
C {devices/lab_pin.sym} 620 1870 0 0 {name=l19_2 lab=vlo}
N 620 1820 665 1820 {}
C {devices/lab_pin.sym} 665 1820 0 1 {name=l19_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1100 1820 0 0 {name=unpark_p W=4 L=0.5 mult=1 nrd=0.035 nrs=0.035 ad=1.16 as=1.16 pd=8.58 ps=8.58}
N 1120 1850 1120 1870 {}
C {devices/lab_pin.sym} 1120 1870 0 0 {name=l20_0 lab=go}
N 1080 1820 1050 1820 {}
C {devices/lab_pin.sym} 1050 1820 0 0 {name=l20_1 lab=park}
N 1120 1790 1120 1770 {}
C {devices/lab_pin.sym} 1120 1770 0 0 {name=l20_2 lab=vhi}
N 1120 1820 1165 1820 {}
C {devices/lab_pin.sym} 1165 1820 0 1 {name=l20_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 2110 0 0 {name=permit_na W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 120 2080 120 2060 {}
C {devices/lab_pin.sym} 120 2060 0 0 {name=l21_0 lab=stopped}
N 80 2110 50 2110 {}
C {devices/lab_pin.sym} 50 2110 0 0 {name=l21_1 lab=go}
N 120 2140 120 2160 {}
C {devices/lab_pin.sym} 120 2160 0 0 {name=l21_2 lab=permit_mid}
N 120 2110 165 2110 {}
C {devices/lab_pin.sym} 165 2110 0 1 {name=l21_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 600 2110 0 0 {name=permit_nb W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 620 2080 620 2060 {}
C {devices/lab_pin.sym} 620 2060 0 0 {name=l22_0 lab=permit_mid}
N 580 2110 550 2110 {}
C {devices/lab_pin.sym} 550 2110 0 0 {name=l22_1 lab=need}
N 620 2140 620 2160 {}
C {devices/lab_pin.sym} 620 2160 0 0 {name=l22_2 lab=vlo}
N 620 2110 665 2110 {}
C {devices/lab_pin.sym} 665 2110 0 1 {name=l22_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1100 2110 0 0 {name=permit_pa W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 1120 2140 1120 2160 {}
C {devices/lab_pin.sym} 1120 2160 0 0 {name=l23_0 lab=stopped}
N 1080 2110 1050 2110 {}
C {devices/lab_pin.sym} 1050 2110 0 0 {name=l23_1 lab=go}
N 1120 2080 1120 2060 {}
C {devices/lab_pin.sym} 1120 2060 0 0 {name=l23_2 lab=vhi}
N 1120 2110 1165 2110 {}
C {devices/lab_pin.sym} 1165 2110 0 1 {name=l23_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 2400 0 0 {name=permit_pb W=8 L=0.5 mult=1 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 120 2430 120 2450 {}
C {devices/lab_pin.sym} 120 2450 0 0 {name=l24_0 lab=stopped}
N 80 2400 50 2400 {}
C {devices/lab_pin.sym} 50 2400 0 0 {name=l24_1 lab=need}
N 120 2370 120 2350 {}
C {devices/lab_pin.sym} 120 2350 0 0 {name=l24_2 lab=vhi}
N 120 2400 165 2400 {}
C {devices/lab_pin.sym} 165 2400 0 1 {name=l24_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 600 2400 0 0 {name=permit_n W=2 L=0.5 mult=1 nrd=0.07 nrs=0.07 ad=0.58 as=0.58 pd=4.58 ps=4.58}
N 620 2370 620 2350 {}
C {devices/lab_pin.sym} 620 2350 0 0 {name=l25_0 lab=run}
N 580 2400 550 2400 {}
C {devices/lab_pin.sym} 550 2400 0 0 {name=l25_1 lab=stopped}
N 620 2430 620 2450 {}
C {devices/lab_pin.sym} 620 2450 0 0 {name=l25_2 lab=vlo}
N 620 2400 665 2400 {}
C {devices/lab_pin.sym} 665 2400 0 1 {name=l25_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1100 2400 0 0 {name=permit_p W=4 L=0.5 mult=1 nrd=0.035 nrs=0.035 ad=1.16 as=1.16 pd=8.58 ps=8.58}
N 1120 2430 1120 2450 {}
C {devices/lab_pin.sym} 1120 2450 0 0 {name=l26_0 lab=run}
N 1080 2400 1050 2400 {}
C {devices/lab_pin.sym} 1050 2400 0 0 {name=l26_1 lab=stopped}
N 1120 2370 1120 2350 {}
C {devices/lab_pin.sym} 1120 2350 0 0 {name=l26_2 lab=vhi}
N 1120 2400 1165 2400 {}
C {devices/lab_pin.sym} 1165 2400 0 1 {name=l26_3 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 100 2690 0 0 {name=interlock_bypass W=16 L=16 MF=1}
N 100 2660 100 2640 {}
C {devices/lab_pin.sym} 100 2640 0 0 {name=l27_0 lab=interlock_mid}
N 100 2720 100 2740 {}
C {devices/lab_pin.sym} 100 2740 0 0 {name=l27_1 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 600 2690 0 0 {name=interlock_bias W=2 L=615 mult=1}
N 600 2720 600 2740 {}
C {devices/lab_pin.sym} 600 2740 0 0 {name=l28_0 lab=interlock_mid}
N 600 2660 600 2640 {}
C {devices/lab_pin.sym} 600 2640 0 0 {name=l28_1 lab=vlo}
N 580 2690 550 2690 {}
C {devices/lab_pin.sym} 550 2690 0 0 {name=l28_2 lab=vss}
