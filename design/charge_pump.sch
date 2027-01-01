v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Regulated two-phase 2:1 converter} 0 -220 0 0 0.65 0.65 {}
C {devices/iopin.sym} 0 -160 0 0 {name=p0 lab=VIN}
C {devices/iopin.sym} 100 -160 0 0 {name=p1 lab=VSS}
C {devices/iopin.sym} 200 -160 0 0 {name=p2 lab=VOUT}
C {devices/iopin.sym} 300 -160 0 0 {name=p3 lab=EN}
C {devices/iopin.sym} 400 -160 0 0 {name=p4 lab=VREF}
C {cp_control.sym} 100 80 0 0 {name=xcontrol}
N -40 -10 -70 -10 {}
C {devices/lab_pin.sym} -70 -10 0 0 {name=l0_0 lab=VIN}
N -40 20 -70 20 {}
C {devices/lab_pin.sym} -70 20 0 0 {name=l0_1 lab=VSS}
N -40 50 -70 50 {}
C {devices/lab_pin.sym} -70 50 0 0 {name=l0_2 lab=VOUT}
N -40 80 -70 80 {}
C {devices/lab_pin.sym} -70 80 0 0 {name=l0_3 lab=EN}
N -40 110 -70 110 {}
C {devices/lab_pin.sym} -70 110 0 0 {name=l0_4 lab=VREF}
N -40 140 -70 140 {}
C {devices/lab_pin.sym} -70 140 0 0 {name=l0_5 lab=well}
N -40 170 -70 170 {}
C {devices/lab_pin.sym} -70 170 0 0 {name=l0_6 lab=bias}
N 240 -10 285 -10 {}
C {devices/lab_pin.sym} 285 -10 0 1 {name=l0_7 lab=run}
N 240 20 285 20 {}
C {devices/lab_pin.sym} 285 20 0 1 {name=l0_8 lab=stopped}
N 240 50 285 50 {}
C {devices/lab_pin.sym} 285 50 0 1 {name=l0_9 lab=wait}
N 240 80 285 80 {}
C {devices/lab_pin.sym} 285 80 0 1 {name=l0_10 lab=enable_ready}
N 240 110 285 110 {}
C {devices/lab_pin.sym} 285 110 0 1 {name=l0_11 lab=vhi}
N 240 140 285 140 {}
C {devices/lab_pin.sym} 285 140 0 1 {name=l0_12 lab=vlo}
C {cp_clock.sym} 600 80 0 0 {name=xclock}
N 460 20 430 20 {}
C {devices/lab_pin.sym} 430 20 0 0 {name=l1_0 lab=VIN}
N 460 50 430 50 {}
C {devices/lab_pin.sym} 430 50 0 0 {name=l1_1 lab=VSS}
N 460 80 430 80 {}
C {devices/lab_pin.sym} 430 80 0 0 {name=l1_2 lab=enable_ready}
N 460 110 430 110 {}
C {devices/lab_pin.sym} 430 110 0 0 {name=l1_3 lab=ring0}
N 460 140 430 140 {}
C {devices/lab_pin.sym} 430 140 0 0 {name=l1_4 lab=auxb}
N 740 20 785 20 {}
C {devices/lab_pin.sym} 785 20 0 1 {name=l1_5 lab=pulse1b}
N 740 50 785 50 {}
C {devices/lab_pin.sym} 785 50 0 1 {name=l1_6 lab=pulse2b}
N 740 80 785 80 {}
C {devices/lab_pin.sym} 785 80 0 1 {name=l1_7 lab=vhi}
N 740 110 785 110 {}
C {devices/lab_pin.sym} 785 110 0 1 {name=l1_8 lab=vlo}
C {cp_rails.sym} 1100 80 0 0 {name=xrails}
N 960 20 930 20 {}
C {devices/lab_pin.sym} 930 20 0 0 {name=l2_0 lab=VIN}
N 960 50 930 50 {}
C {devices/lab_pin.sym} 930 50 0 0 {name=l2_1 lab=VSS}
N 960 80 930 80 {}
C {devices/lab_pin.sym} 930 80 0 0 {name=l2_2 lab=EN}
N 960 110 930 110 {}
C {devices/lab_pin.sym} 930 110 0 0 {name=l2_3 lab=VREF}
N 960 140 930 140 {}
C {devices/lab_pin.sym} 930 140 0 0 {name=l2_4 lab=bias}
N 1240 20 1285 20 {}
C {devices/lab_pin.sym} 1285 20 0 1 {name=l2_5 lab=plate}
N 1240 50 1285 50 {}
C {devices/lab_pin.sym} 1285 50 0 1 {name=l2_6 lab=auxrail}
N 1240 80 1285 80 {}
C {devices/lab_pin.sym} 1285 80 0 1 {name=l2_7 lab=vhi}
N 1240 110 1285 110 {}
C {devices/lab_pin.sym} 1285 110 0 1 {name=l2_8 lab=vlo}
C {cp_well.sym} 100 370 0 0 {name=xwell}
N -40 280 -70 280 {}
C {devices/lab_pin.sym} -70 280 0 0 {name=l3_0 lab=VIN}
N -40 310 -70 310 {}
C {devices/lab_pin.sym} -70 310 0 0 {name=l3_1 lab=VSS}
N -40 340 -70 340 {}
C {devices/lab_pin.sym} -70 340 0 0 {name=l3_2 lab=VOUT}
N -40 370 -70 370 {}
C {devices/lab_pin.sym} -70 370 0 0 {name=l3_3 lab=ring0}
N -40 400 -70 400 {}
C {devices/lab_pin.sym} -70 400 0 0 {name=l3_4 lab=auxb}
N -40 430 -70 430 {}
C {devices/lab_pin.sym} -70 430 0 0 {name=l3_5 lab=pulse1b}
N -40 460 -70 460 {}
C {devices/lab_pin.sym} -70 460 0 0 {name=l3_6 lab=pulse2b}
N 240 280 285 280 {}
C {devices/lab_pin.sym} 285 280 0 1 {name=l3_7 lab=auxrail}
N 240 310 285 310 {}
C {devices/lab_pin.sym} 285 310 0 1 {name=l3_8 lab=well}
N 240 340 285 340 {}
C {devices/lab_pin.sym} 285 340 0 1 {name=l3_9 lab=EN}
N 240 370 285 370 {}
C {devices/lab_pin.sym} 285 370 0 1 {name=l3_10 lab=enable_ready}
N 240 400 285 400 {}
C {devices/lab_pin.sym} 285 400 0 1 {name=l3_11 lab=vhi}
N 240 430 285 430 {}
C {devices/lab_pin.sym} 285 430 0 1 {name=l3_12 lab=vlo}
C {cp_leg.sym} 600 370 0 0 {name=xleg1}
N 460 250 430 250 {}
C {devices/lab_pin.sym} 430 250 0 0 {name=l4_0 lab=VIN}
N 460 280 430 280 {}
C {devices/lab_pin.sym} 430 280 0 0 {name=l4_1 lab=VSS}
N 460 310 430 310 {}
C {devices/lab_pin.sym} 430 310 0 0 {name=l4_2 lab=raw}
N 460 340 430 340 {}
C {devices/lab_pin.sym} 430 340 0 0 {name=l4_3 lab=EN}
N 460 370 430 370 {}
C {devices/lab_pin.sym} 430 370 0 0 {name=l4_4 lab=ring0}
N 460 400 430 400 {}
C {devices/lab_pin.sym} 430 400 0 0 {name=l4_5 lab=run}
N 460 430 430 430 {}
C {devices/lab_pin.sym} 430 430 0 0 {name=l4_6 lab=wait}
N 460 460 430 460 {}
C {devices/lab_pin.sym} 430 460 0 0 {name=l4_7 lab=isolate}
N 740 250 785 250 {}
C {devices/lab_pin.sym} 785 250 0 1 {name=l4_8 lab=iso_set}
N 740 280 785 280 {}
C {devices/lab_pin.sym} 785 280 0 1 {name=l4_9 lab=plate}
N 740 310 785 310 {}
C {devices/lab_pin.sym} 785 310 0 1 {name=l4_10 lab=well}
N 740 340 785 340 {}
C {devices/lab_pin.sym} 785 340 0 1 {name=l4_11 lab=f1}
N 740 370 785 370 {}
C {devices/lab_pin.sym} 785 370 0 1 {name=l4_12 lab=f2}
N 740 400 785 400 {}
C {devices/lab_pin.sym} 785 400 0 1 {name=l4_13 lab=vhi}
N 740 430 785 430 {}
C {devices/lab_pin.sym} 785 430 0 1 {name=l4_14 lab=vlo}
C {cp_leg.sym} 1100 370 0 0 {name=xleg2}
N 960 250 930 250 {}
C {devices/lab_pin.sym} 930 250 0 0 {name=l5_0 lab=VIN}
N 960 280 930 280 {}
C {devices/lab_pin.sym} 930 280 0 0 {name=l5_1 lab=VSS}
N 960 310 930 310 {}
C {devices/lab_pin.sym} 930 310 0 0 {name=l5_2 lab=raw}
N 960 340 930 340 {}
C {devices/lab_pin.sym} 930 340 0 0 {name=l5_3 lab=EN}
N 960 370 930 370 {}
C {devices/lab_pin.sym} 930 370 0 0 {name=l5_4 lab=auxb}
N 960 400 930 400 {}
C {devices/lab_pin.sym} 930 400 0 0 {name=l5_5 lab=run}
N 960 430 930 430 {}
C {devices/lab_pin.sym} 930 430 0 0 {name=l5_6 lab=wait}
N 960 460 930 460 {}
C {devices/lab_pin.sym} 930 460 0 0 {name=l5_7 lab=isolate}
N 1240 250 1285 250 {}
C {devices/lab_pin.sym} 1285 250 0 1 {name=l5_8 lab=iso_set}
N 1240 280 1285 280 {}
C {devices/lab_pin.sym} 1285 280 0 1 {name=l5_9 lab=plate}
N 1240 310 1285 310 {}
C {devices/lab_pin.sym} 1285 310 0 1 {name=l5_10 lab=well}
N 1240 340 1285 340 {}
C {devices/lab_pin.sym} 1285 340 0 1 {name=l5_11 lab=f2}
N 1240 370 1285 370 {}
C {devices/lab_pin.sym} 1285 370 0 1 {name=l5_12 lab=f1}
N 1240 400 1285 400 {}
C {devices/lab_pin.sym} 1285 400 0 1 {name=l5_13 lab=vhi}
N 1240 430 1285 430 {}
C {devices/lab_pin.sym} 1285 430 0 1 {name=l5_14 lab=vlo}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 660 0 0 {name=enbuf_n W=2 L=0.5 mult=1 nrd=0.07 nrs=0.07 ad=0.58 as=0.58 pd=4.58 ps=4.58}
N 120 630 120 610 {}
C {devices/lab_pin.sym} 120 610 0 0 {name=l6_0 lab=off}
N 80 660 50 660 {}
C {devices/lab_pin.sym} 50 660 0 0 {name=l6_1 lab=EN}
N 120 690 120 710 {}
C {devices/lab_pin.sym} 120 710 0 0 {name=l6_2 lab=vlo}
N 120 660 165 660 {}
C {devices/lab_pin.sym} 165 660 0 1 {name=l6_3 lab=VSS}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 600 660 0 0 {name=enbuf_p W=4 L=0.5 mult=1 nrd=0.035 nrs=0.035 ad=1.16 as=1.16 pd=8.58 ps=8.58}
N 620 690 620 710 {}
C {devices/lab_pin.sym} 620 710 0 0 {name=l7_0 lab=off}
N 580 660 550 660 {}
C {devices/lab_pin.sym} 550 660 0 0 {name=l7_1 lab=EN}
N 620 630 620 610 {}
C {devices/lab_pin.sym} 620 610 0 0 {name=l7_2 lab=vhi}
N 620 660 665 660 {}
C {devices/lab_pin.sym} 665 660 0 1 {name=l7_3 lab=VIN}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1100 660 0 0 {name=iso_p W=5 L=0.5 mult=1 nrd=0.028 nrs=0.028 ad=1.45 as=1.45 pd=10.58 ps=10.58}
N 1120 690 1120 710 {}
C {devices/lab_pin.sym} 1120 710 0 0 {name=l8_0 lab=isolate}
N 1080 660 1050 660 {}
C {devices/lab_pin.sym} 1050 660 0 0 {name=l8_1 lab=iso_set}
N 1120 630 1120 610 {}
C {devices/lab_pin.sym} 1120 610 0 0 {name=l8_2 lab=well}
N 1120 660 1165 660 {}
C {devices/lab_pin.sym} 1165 660 0 1 {name=l8_3 lab=well}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 950 0 0 {name=iso_q W=5 L=0.5 mult=1 nrd=0.028 nrs=0.028 ad=1.45 as=1.45 pd=10.58 ps=10.58}
N 120 980 120 1000 {}
C {devices/lab_pin.sym} 120 1000 0 0 {name=l9_0 lab=iso_set}
N 80 950 50 950 {}
C {devices/lab_pin.sym} 50 950 0 0 {name=l9_1 lab=isolate}
N 120 920 120 900 {}
C {devices/lab_pin.sym} 120 900 0 0 {name=l9_2 lab=well}
N 120 950 165 950 {}
C {devices/lab_pin.sym} 165 950 0 1 {name=l9_3 lab=well}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 600 950 0 0 {name=iso_open W=20 L=0.5 mult=1 nrd=0.007 nrs=0.007 ad=5.8 as=5.8 pd=40.58 ps=40.58}
N 620 920 620 900 {}
C {devices/lab_pin.sym} 620 900 0 0 {name=l10_0 lab=isolate}
N 580 950 550 950 {}
C {devices/lab_pin.sym} 550 950 0 0 {name=l10_1 lab=run}
N 620 980 620 1000 {}
C {devices/lab_pin.sym} 620 1000 0 0 {name=l10_2 lab=VSS}
N 620 950 665 950 {}
C {devices/lab_pin.sym} 665 950 0 1 {name=l10_3 lab=VSS}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1100 950 0 0 {name=iso_close W=20 L=0.5 mult=1 nrd=0.007 nrs=0.007 ad=5.8 as=5.8 pd=40.58 ps=40.58}
N 1120 920 1120 900 {}
C {devices/lab_pin.sym} 1120 900 0 0 {name=l11_0 lab=iso_set}
N 1080 950 1050 950 {}
C {devices/lab_pin.sym} 1050 950 0 0 {name=l11_1 lab=stopped}
N 1120 980 1120 1000 {}
C {devices/lab_pin.sym} 1120 1000 0 0 {name=l11_2 lab=VSS}
N 1120 950 1165 950 {}
C {devices/lab_pin.sym} 1165 950 0 1 {name=l11_3 lab=VSS}
C {sky130_fd_pr/res_high_po.sym} 100 1240 0 0 {name=isolated W=2 L=6159.05 mult=1}
N 100 1270 100 1290 {}
C {devices/lab_pin.sym} 100 1290 0 0 {name=l12_0 lab=well}
N 100 1210 100 1190 {}
C {devices/lab_pin.sym} 100 1190 0 0 {name=l12_1 lab=isolate}
N 80 1240 50 1240 {}
C {devices/lab_pin.sym} 50 1240 0 0 {name=l12_2 lab=VSS}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 600 1240 0 0 {name=precharge W=20 L=0.5 mult=12 nrd=0.007 nrs=0.007 ad=5.8 as=5.8 pd=40.58 ps=40.58}
N 620 1210 620 1190 {}
C {devices/lab_pin.sym} 620 1190 0 0 {name=l13_0 lab=VIN}
N 580 1240 550 1240 {}
C {devices/lab_pin.sym} 550 1240 0 0 {name=l13_1 lab=EN}
N 620 1270 620 1290 {}
C {devices/lab_pin.sym} 620 1290 0 0 {name=l13_2 lab=VOUT}
N 620 1240 665 1240 {}
C {devices/lab_pin.sym} 665 1240 0 1 {name=l13_3 lab=VSS}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1100 1240 0 0 {name=dump W=16 L=0.5 mult=4 nrd=0.00875 nrs=0.00875 ad=4.64 as=4.64 pd=32.58 ps=32.58}
N 1120 1210 1120 1190 {}
C {devices/lab_pin.sym} 1120 1190 0 0 {name=l14_0 lab=VOUT}
N 1080 1240 1050 1240 {}
C {devices/lab_pin.sym} 1050 1240 0 0 {name=l14_1 lab=off}
N 1120 1270 1120 1290 {}
C {devices/lab_pin.sym} 1120 1290 0 0 {name=l14_2 lab=discharge_mid}
N 1120 1240 1165 1240 {}
C {devices/lab_pin.sym} 1165 1240 0 1 {name=l14_3 lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 100 1530 0 0 {name=out W=49.85 L=49.85 MF=20}
N 100 1500 100 1480 {}
C {devices/lab_pin.sym} 100 1480 0 0 {name=l15_0 lab=VOUT}
N 100 1560 100 1580 {}
C {devices/lab_pin.sym} 100 1580 0 0 {name=l15_1 lab=VSS}
C {sky130_fd_pr/res_high_po.sym} 600 1530 0 0 {name=output_series W=2 L=1.33 mult=16}
N 600 1560 600 1580 {}
C {devices/lab_pin.sym} 600 1580 0 0 {name=l16_0 lab=raw}
N 600 1500 600 1480 {}
C {devices/lab_pin.sym} 600 1480 0 0 {name=l16_1 lab=VOUT}
N 580 1530 550 1530 {}
C {devices/lab_pin.sym} 550 1530 0 0 {name=l16_2 lab=VSS}
C {sky130_fd_pr/res_high_po.sym} 1100 1530 0 0 {name=output_bleed W=2 L=6159.05 mult=1}
N 1100 1560 1100 1580 {}
C {devices/lab_pin.sym} 1100 1580 0 0 {name=l17_0 lab=raw}
N 1100 1500 1100 1480 {}
C {devices/lab_pin.sym} 1100 1480 0 0 {name=l17_1 lab=VSS}
N 1080 1530 1050 1530 {}
C {devices/lab_pin.sym} 1050 1530 0 0 {name=l17_2 lab=VSS}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 1820 0 0 {name=pulse_end W=16 L=0.5 mult=4 nrd=0.00875 nrs=0.00875 ad=4.64 as=4.64 pd=32.58 ps=32.58}
N 120 1790 120 1770 {}
C {devices/lab_pin.sym} 120 1770 0 0 {name=l18_0 lab=discharge_mid}
N 80 1820 50 1820 {}
C {devices/lab_pin.sym} 50 1820 0 0 {name=l18_1 lab=enable_ready}
N 120 1850 120 1870 {}
C {devices/lab_pin.sym} 120 1870 0 0 {name=l18_2 lab=VSS}
N 120 1820 165 1820 {}
C {devices/lab_pin.sym} 165 1820 0 1 {name=l18_3 lab=VSS}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 600 1820 0 0 {name=head W=25 L=0.5 mult=50 nrd=0.0056 nrs=0.0056 ad=7.249999999999999 as=7.249999999999999 pd=50.58 ps=50.58}
N 620 1850 620 1870 {}
C {devices/lab_pin.sym} 620 1870 0 0 {name=l19_0 lab=vhi}
N 580 1820 550 1820 {}
C {devices/lab_pin.sym} 550 1820 0 0 {name=l19_1 lab=head_gate}
N 620 1790 620 1770 {}
C {devices/lab_pin.sym} 620 1770 0 0 {name=l19_2 lab=VIN}
N 620 1820 665 1820 {}
C {devices/lab_pin.sym} 665 1820 0 1 {name=l19_3 lab=VIN}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1100 1820 0 0 {name=foot W=25 L=0.5 mult=60 nrd=0.0056 nrs=0.0056 ad=7.249999999999999 as=7.249999999999999 pd=50.58 ps=50.58}
N 1120 1790 1120 1770 {}
C {devices/lab_pin.sym} 1120 1770 0 0 {name=l20_0 lab=vlo}
N 1080 1820 1050 1820 {}
C {devices/lab_pin.sym} 1050 1820 0 0 {name=l20_1 lab=foot_gate}
N 1120 1850 1120 1870 {}
C {devices/lab_pin.sym} 1120 1870 0 0 {name=l20_2 lab=VSS}
N 1120 1820 1165 1820 {}
C {devices/lab_pin.sym} 1165 1820 0 1 {name=l20_3 lab=VSS}
C {sky130_fd_pr/res_high_po.sym} 100 2110 0 0 {name=head_ref W=2 L=500 mult=1}
N 100 2140 100 2160 {}
C {devices/lab_pin.sym} 100 2160 0 0 {name=l21_0 lab=vhi}
N 100 2080 100 2060 {}
C {devices/lab_pin.sym} 100 2060 0 0 {name=l21_1 lab=head_gate}
N 80 2110 50 2110 {}
C {devices/lab_pin.sym} 50 2110 0 0 {name=l21_2 lab=VSS}
C {sky130_fd_pr/res_high_po.sym} 600 2110 0 0 {name=head_div W=2 L=1300 mult=1}
N 600 2140 600 2160 {}
C {devices/lab_pin.sym} 600 2160 0 0 {name=l22_0 lab=head_gate}
N 600 2080 600 2060 {}
C {devices/lab_pin.sym} 600 2060 0 0 {name=l22_1 lab=VSS}
N 580 2110 550 2110 {}
C {devices/lab_pin.sym} 550 2110 0 0 {name=l22_2 lab=VSS}
C {sky130_fd_pr/res_high_po.sym} 1100 2110 0 0 {name=foot_ref W=2 L=500 mult=1}
N 1100 2140 1100 2160 {}
C {devices/lab_pin.sym} 1100 2160 0 0 {name=l23_0 lab=vlo}
N 1100 2080 1100 2060 {}
C {devices/lab_pin.sym} 1100 2060 0 0 {name=l23_1 lab=foot_gate}
N 1080 2110 1050 2110 {}
C {devices/lab_pin.sym} 1050 2110 0 0 {name=l23_2 lab=VSS}
C {sky130_fd_pr/res_high_po.sym} 100 2400 0 0 {name=foot_div W=2 L=1300 mult=1}
N 100 2430 100 2450 {}
C {devices/lab_pin.sym} 100 2450 0 0 {name=l24_0 lab=foot_gate}
N 100 2370 100 2350 {}
C {devices/lab_pin.sym} 100 2350 0 0 {name=l24_1 lab=VIN}
N 80 2400 50 2400 {}
C {devices/lab_pin.sym} 50 2400 0 0 {name=l24_2 lab=VSS}
C {sky130_fd_pr/res_high_po.sym} 600 2400 0 0 {name=rail_load W=2 L=150 mult=1}
N 600 2430 600 2450 {}
C {devices/lab_pin.sym} 600 2450 0 0 {name=l25_0 lab=vhi}
N 600 2370 600 2350 {}
C {devices/lab_pin.sym} 600 2350 0 0 {name=l25_1 lab=vlo}
N 580 2400 550 2400 {}
C {devices/lab_pin.sym} 550 2400 0 0 {name=l25_2 lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1100 2400 0 0 {name=highcap W=50 L=50 MF=20}
N 1100 2370 1100 2350 {}
C {devices/lab_pin.sym} 1100 2350 0 0 {name=l26_0 lab=vhi}
N 1100 2430 1100 2450 {}
C {devices/lab_pin.sym} 1100 2450 0 0 {name=l26_1 lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 100 2690 0 0 {name=lowcap W=50 L=50 MF=40}
N 100 2660 100 2640 {}
C {devices/lab_pin.sym} 100 2640 0 0 {name=l27_0 lab=vlo}
N 100 2720 100 2740 {}
C {devices/lab_pin.sym} 100 2740 0 0 {name=l27_1 lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 600 2690 0 0 {name=discharge_bypass W=16 L=16 MF=1}
N 600 2660 600 2640 {}
C {devices/lab_pin.sym} 600 2640 0 0 {name=l28_0 lab=discharge_mid}
N 600 2720 600 2740 {}
C {devices/lab_pin.sym} 600 2740 0 0 {name=l28_1 lab=VSS}
C {sky130_fd_pr/res_high_po.sym} 1100 2690 0 0 {name=discharge_bias W=2 L=615 mult=1}
N 1100 2720 1100 2740 {}
C {devices/lab_pin.sym} 1100 2740 0 0 {name=l29_0 lab=discharge_mid}
N 1100 2660 1100 2640 {}
C {devices/lab_pin.sym} 1100 2640 0 0 {name=l29_1 lab=vlo}
N 1080 2690 1050 2690 {}
C {devices/lab_pin.sym} 1050 2690 0 0 {name=l29_2 lab=VSS}
