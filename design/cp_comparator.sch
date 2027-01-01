v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {PMOS input comparator} 0 -220 0 0 0.65 0.65 {}
C {devices/iopin.sym} 0 -160 0 0 {name=p0 lab=vdd}
C {devices/iopin.sym} 100 -160 0 0 {name=p1 lab=inp}
C {devices/iopin.sym} 200 -160 0 0 {name=p2 lab=inn}
C {devices/iopin.sym} 300 -160 0 0 {name=p3 lab=pump_en}
C {devices/iopin.sym} 400 -160 0 0 {name=p4 lab=ibias}
C {devices/iopin.sym} 500 -160 0 0 {name=p5 lab=vss}
C {devices/iopin.sym} 600 -160 0 0 {name=p6 lab=vhi}
C {devices/iopin.sym} 700 -160 0 0 {name=p7 lab=vlo}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 80 0 0 {name=mpb W=4 L=2 mult=1 nrd=0.035 nrs=0.035 ad=1.16 as=1.16 pd=8.58 ps=8.58}
N 120 110 120 130 {}
C {devices/lab_pin.sym} 120 130 0 0 {name=l0_0 lab=ibias}
N 80 80 50 80 {}
C {devices/lab_pin.sym} 50 80 0 0 {name=l0_1 lab=ibias}
N 120 50 120 30 {}
C {devices/lab_pin.sym} 120 30 0 0 {name=l0_2 lab=vhi}
N 120 80 165 80 {}
C {devices/lab_pin.sym} 165 80 0 1 {name=l0_3 lab=vdd}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 80 0 0 {name=mpt W=32 L=2 mult=1 nrd=0.004375 nrs=0.004375 ad=9.28 as=9.28 pd=64.58 ps=64.58}
N 500 110 500 130 {}
C {devices/lab_pin.sym} 500 130 0 0 {name=l1_0 lab=tail}
N 460 80 430 80 {}
C {devices/lab_pin.sym} 430 80 0 0 {name=l1_1 lab=ibias}
N 500 50 500 30 {}
C {devices/lab_pin.sym} 500 30 0 0 {name=l1_2 lab=vhi}
N 500 80 545 80 {}
C {devices/lab_pin.sym} 545 80 0 1 {name=l1_3 lab=vdd}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 860 80 0 0 {name=m1 W=40 L=1 mult=1 nrd=0.0035 nrs=0.0035 ad=11.6 as=11.6 pd=80.58 ps=80.58}
N 880 110 880 130 {}
C {devices/lab_pin.sym} 880 130 0 0 {name=l2_0 lab=n1}
N 840 80 810 80 {}
C {devices/lab_pin.sym} 810 80 0 0 {name=l2_1 lab=inp}
N 880 50 880 30 {}
C {devices/lab_pin.sym} 880 30 0 0 {name=l2_2 lab=tail}
N 880 80 925 80 {}
C {devices/lab_pin.sym} 925 80 0 1 {name=l2_3 lab=vdd}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 80 0 0 {name=m2 W=40 L=1 mult=1 nrd=0.0035 nrs=0.0035 ad=11.6 as=11.6 pd=80.58 ps=80.58}
N 1260 110 1260 130 {}
C {devices/lab_pin.sym} 1260 130 0 0 {name=l3_0 lab=nd}
N 1220 80 1190 80 {}
C {devices/lab_pin.sym} 1190 80 0 0 {name=l3_1 lab=inn}
N 1260 50 1260 30 {}
C {devices/lab_pin.sym} 1260 30 0 0 {name=l3_2 lab=tail}
N 1260 80 1305 80 {}
C {devices/lab_pin.sym} 1305 80 0 1 {name=l3_3 lab=vdd}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 100 260 0 0 {name=m3 W=5 L=2 mult=1 nrd=0.028 nrs=0.028 ad=1.45 as=1.45 pd=10.58 ps=10.58}
N 120 230 120 210 {}
C {devices/lab_pin.sym} 120 210 0 0 {name=l4_0 lab=n1}
N 80 260 50 260 {}
C {devices/lab_pin.sym} 50 260 0 0 {name=l4_1 lab=nd}
N 120 290 120 310 {}
C {devices/lab_pin.sym} 120 310 0 0 {name=l4_2 lab=vlo}
N 120 260 165 260 {}
C {devices/lab_pin.sym} 165 260 0 1 {name=l4_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 480 260 0 0 {name=m4 W=5 L=2 mult=1 nrd=0.028 nrs=0.028 ad=1.45 as=1.45 pd=10.58 ps=10.58}
N 500 230 500 210 {}
C {devices/lab_pin.sym} 500 210 0 0 {name=l5_0 lab=nd}
N 460 260 430 260 {}
C {devices/lab_pin.sym} 430 260 0 0 {name=l5_1 lab=nd}
N 500 290 500 310 {}
C {devices/lab_pin.sym} 500 310 0 0 {name=l5_2 lab=vlo}
N 500 260 545 260 {}
C {devices/lab_pin.sym} 545 260 0 1 {name=l5_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 860 260 0 0 {name=m5 W=5 L=2 mult=1 nrd=0.028 nrs=0.028 ad=1.45 as=1.45 pd=10.58 ps=10.58}
N 880 230 880 210 {}
C {devices/lab_pin.sym} 880 210 0 0 {name=l6_0 lab=n2}
N 840 260 810 260 {}
C {devices/lab_pin.sym} 810 260 0 0 {name=l6_1 lab=n1}
N 880 290 880 310 {}
C {devices/lab_pin.sym} 880 310 0 0 {name=l6_2 lab=vlo}
N 880 260 925 260 {}
C {devices/lab_pin.sym} 925 260 0 1 {name=l6_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 260 0 0 {name=m6 W=16 L=2 mult=1 nrd=0.00875 nrs=0.00875 ad=4.64 as=4.64 pd=32.58 ps=32.58}
N 1260 290 1260 310 {}
C {devices/lab_pin.sym} 1260 310 0 0 {name=l7_0 lab=n2}
N 1220 260 1190 260 {}
C {devices/lab_pin.sym} 1190 260 0 0 {name=l7_1 lab=ibias}
N 1260 230 1260 210 {}
C {devices/lab_pin.sym} 1260 210 0 0 {name=l7_2 lab=vhi}
N 1260 260 1305 260 {}
C {devices/lab_pin.sym} 1305 260 0 1 {name=l7_3 lab=vdd}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 440 0 0 {name=i1p W=2 L=1 mult=1 nrd=0.07 nrs=0.07 ad=0.58 as=0.58 pd=4.58 ps=4.58}
N 120 470 120 490 {}
C {devices/lab_pin.sym} 120 490 0 0 {name=l8_0 lab=pump_en}
N 80 440 50 440 {}
C {devices/lab_pin.sym} 50 440 0 0 {name=l8_1 lab=n2}
N 120 410 120 390 {}
C {devices/lab_pin.sym} 120 390 0 0 {name=l8_2 lab=vhi}
N 120 440 165 440 {}
C {devices/lab_pin.sym} 165 440 0 1 {name=l8_3 lab=vdd}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 480 440 0 0 {name=i1n W=1 L=1 mult=1 nrd=0.14 nrs=0.14 ad=0.29 as=0.29 pd=2.58 ps=2.58}
N 500 410 500 390 {}
C {devices/lab_pin.sym} 500 390 0 0 {name=l9_0 lab=pump_en}
N 460 440 430 440 {}
C {devices/lab_pin.sym} 430 440 0 0 {name=l9_1 lab=n2}
N 500 470 500 490 {}
C {devices/lab_pin.sym} 500 490 0 0 {name=l9_2 lab=vlo}
N 500 440 545 440 {}
C {devices/lab_pin.sym} 545 440 0 1 {name=l9_3 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 860 440 0 0 {name=load_n1 W=16 L=16 MF=1}
N 860 410 860 390 {}
C {devices/lab_pin.sym} 860 390 0 0 {name=l10_0 lab=n1}
N 860 470 860 490 {}
C {devices/lab_pin.sym} 860 490 0 0 {name=l10_1 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1240 440 0 0 {name=load_nd W=16 L=16 MF=1}
N 1240 410 1240 390 {}
C {devices/lab_pin.sym} 1240 390 0 0 {name=l11_0 lab=nd}
N 1240 470 1240 490 {}
C {devices/lab_pin.sym} 1240 490 0 0 {name=l11_1 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 100 620 0 0 {name=load_pump_en W=16 L=16 MF=1}
N 100 590 100 570 {}
C {devices/lab_pin.sym} 100 570 0 0 {name=l12_0 lab=pump_en}
N 100 650 100 670 {}
C {devices/lab_pin.sym} 100 670 0 0 {name=l12_1 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 480 620 0 0 {name=restore_n1 W=2 L=6159 mult=1}
N 480 650 480 670 {}
C {devices/lab_pin.sym} 480 670 0 0 {name=l13_0 lab=n1}
N 480 590 480 570 {}
C {devices/lab_pin.sym} 480 570 0 0 {name=l13_1 lab=vlo}
N 460 620 430 620 {}
C {devices/lab_pin.sym} 430 620 0 0 {name=l13_2 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 860 620 0 0 {name=restore_nd W=2 L=6159 mult=1}
N 860 650 860 670 {}
C {devices/lab_pin.sym} 860 670 0 0 {name=l14_0 lab=nd}
N 860 590 860 570 {}
C {devices/lab_pin.sym} 860 570 0 0 {name=l14_1 lab=vlo}
N 840 620 810 620 {}
C {devices/lab_pin.sym} 810 620 0 0 {name=l14_2 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 1240 620 0 0 {name=restore_pump_en W=2 L=6159 mult=1}
N 1240 650 1240 670 {}
C {devices/lab_pin.sym} 1240 670 0 0 {name=l15_0 lab=pump_en}
N 1240 590 1240 570 {}
C {devices/lab_pin.sym} 1240 570 0 0 {name=l15_1 lab=vlo}
N 1220 620 1190 620 {}
C {devices/lab_pin.sym} 1190 620 0 0 {name=l15_2 lab=vss}
