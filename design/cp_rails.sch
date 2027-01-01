v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Regulated plate and auxiliary driver supplies} 0 -220 0 0 0.65 0.65 {}
C {devices/iopin.sym} 0 -160 0 0 {name=p0 lab=vin}
C {devices/iopin.sym} 100 -160 0 0 {name=p1 lab=vss}
C {devices/iopin.sym} 200 -160 0 0 {name=p2 lab=en}
C {devices/iopin.sym} 300 -160 0 0 {name=p3 lab=ref}
C {devices/iopin.sym} 400 -160 0 0 {name=p4 lab=bias}
C {devices/iopin.sym} 500 -160 0 0 {name=p5 lab=plate}
C {devices/iopin.sym} 600 -160 0 0 {name=p6 lab=auxrail}
C {devices/iopin.sym} 700 -160 0 0 {name=p7 lab=vhi}
C {devices/iopin.sym} 0 -130 0 0 {name=p8 lab=vlo}
C {sky130_fd_pr/res_high_po.sym} 100 80 0 0 {name=platert W=2 L=141.066 mult=1}
N 100 110 100 130 {}
C {devices/lab_pin.sym} 100 130 0 0 {name=l0_0 lab=vin}
N 100 50 100 30 {}
C {devices/lab_pin.sym} 100 30 0 0 {name=l0_1 lab=plate_sense}
N 80 80 50 80 {}
C {devices/lab_pin.sym} 50 80 0 0 {name=l0_2 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 480 80 0 0 {name=platerr W=2 L=141.066 mult=1}
N 480 110 480 130 {}
C {devices/lab_pin.sym} 480 130 0 0 {name=l1_0 lab=plate}
N 480 50 480 30 {}
C {devices/lab_pin.sym} 480 30 0 0 {name=l1_1 lab=plate_sense}
N 460 80 430 80 {}
C {devices/lab_pin.sym} 430 80 0 0 {name=l1_2 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 860 80 0 0 {name=platerb W=2 L=60.3665 mult=1}
N 860 110 860 130 {}
C {devices/lab_pin.sym} 860 130 0 0 {name=l2_0 lab=plate_sense}
N 860 50 860 30 {}
C {devices/lab_pin.sym} 860 30 0 0 {name=l2_1 lab=vss}
N 840 80 810 80 {}
C {devices/lab_pin.sym} 810 80 0 0 {name=l2_2 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 80 0 0 {name=platebias W=8 L=2 mult=2 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 1260 110 1260 130 {}
C {devices/lab_pin.sym} 1260 130 0 0 {name=l3_0 lab=platetail}
N 1220 80 1190 80 {}
C {devices/lab_pin.sym} 1190 80 0 0 {name=l3_1 lab=bias}
N 1260 50 1260 30 {}
C {devices/lab_pin.sym} 1260 30 0 0 {name=l3_2 lab=vhi}
N 1260 80 1305 80 {}
C {devices/lab_pin.sym} 1305 80 0 1 {name=l3_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 260 0 0 {name=platesense W=20 L=1 mult=1 nrd=0.007 nrs=0.007 ad=5.8 as=5.8 pd=40.58 ps=40.58}
N 120 290 120 310 {}
C {devices/lab_pin.sym} 120 310 0 0 {name=l4_0 lab=platemir}
N 80 260 50 260 {}
C {devices/lab_pin.sym} 50 260 0 0 {name=l4_1 lab=plate_sense}
N 120 230 120 210 {}
C {devices/lab_pin.sym} 120 210 0 0 {name=l4_2 lab=platetail}
N 120 260 165 260 {}
C {devices/lab_pin.sym} 165 260 0 1 {name=l4_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 260 0 0 {name=plateref W=20 L=1 mult=1 nrd=0.007 nrs=0.007 ad=5.8 as=5.8 pd=40.58 ps=40.58}
N 500 290 500 310 {}
C {devices/lab_pin.sym} 500 310 0 0 {name=l5_0 lab=plate_g}
N 460 260 430 260 {}
C {devices/lab_pin.sym} 430 260 0 0 {name=l5_1 lab=ref}
N 500 230 500 210 {}
C {devices/lab_pin.sym} 500 210 0 0 {name=l5_2 lab=platetail}
N 500 260 545 260 {}
C {devices/lab_pin.sym} 545 260 0 1 {name=l5_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 860 260 0 0 {name=platemir W=4 L=1 mult=1 nrd=0.035 nrs=0.035 ad=1.16 as=1.16 pd=8.58 ps=8.58}
N 880 230 880 210 {}
C {devices/lab_pin.sym} 880 210 0 0 {name=l6_0 lab=platemir}
N 840 260 810 260 {}
C {devices/lab_pin.sym} 810 260 0 0 {name=l6_1 lab=platemir}
N 880 290 880 310 {}
C {devices/lab_pin.sym} 880 310 0 0 {name=l6_2 lab=vlo}
N 880 260 925 260 {}
C {devices/lab_pin.sym} 925 260 0 1 {name=l6_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1240 260 0 0 {name=plateload W=4 L=1 mult=1 nrd=0.035 nrs=0.035 ad=1.16 as=1.16 pd=8.58 ps=8.58}
N 1260 230 1260 210 {}
C {devices/lab_pin.sym} 1260 210 0 0 {name=l7_0 lab=plate_g}
N 1220 260 1190 260 {}
C {devices/lab_pin.sym} 1190 260 0 0 {name=l7_1 lab=platemir}
N 1260 290 1260 310 {}
C {devices/lab_pin.sym} 1260 310 0 0 {name=l7_2 lab=vlo}
N 1260 260 1305 260 {}
C {devices/lab_pin.sym} 1305 260 0 1 {name=l7_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 440 0 0 {name=platepass W=25 L=0.5 mult=80 nrd=0.0056 nrs=0.0056 ad=7.25 as=7.25 pd=50.58 ps=50.58}
N 120 470 120 490 {}
C {devices/lab_pin.sym} 120 490 0 0 {name=l8_0 lab=plate}
N 80 440 50 440 {}
C {devices/lab_pin.sym} 50 440 0 0 {name=l8_1 lab=plate_g}
N 120 410 120 390 {}
C {devices/lab_pin.sym} 120 390 0 0 {name=l8_2 lab=vin}
N 120 440 165 440 {}
C {devices/lab_pin.sym} 165 440 0 1 {name=l8_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 440 0 0 {name=plateoff W=2 L=0.5 mult=1 nrd=0.07 nrs=0.07 ad=0.58 as=0.58 pd=4.58 ps=4.58}
N 500 470 500 490 {}
C {devices/lab_pin.sym} 500 490 0 0 {name=l9_0 lab=plate_g}
N 460 440 430 440 {}
C {devices/lab_pin.sym} 430 440 0 0 {name=l9_1 lab=en}
N 500 410 500 390 {}
C {devices/lab_pin.sym} 500 390 0 0 {name=l9_2 lab=vin}
N 500 440 545 440 {}
C {devices/lab_pin.sym} 545 440 0 1 {name=l9_3 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 860 440 0 0 {name=platecomp W=30 L=30 MF=1}
N 860 410 860 390 {}
C {devices/lab_pin.sym} 860 390 0 0 {name=l10_0 lab=plate_g}
N 860 470 860 490 {}
C {devices/lab_pin.sym} 860 490 0 0 {name=l10_1 lab=plate}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1240 440 0 0 {name=platebypass W=50 L=50 MF=12}
N 1240 410 1240 390 {}
C {devices/lab_pin.sym} 1240 390 0 0 {name=l11_0 lab=plate}
N 1240 470 1240 490 {}
C {devices/lab_pin.sym} 1240 490 0 0 {name=l11_1 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 100 620 0 0 {name=auxrailrt W=2 L=157.1 mult=1}
N 100 650 100 670 {}
C {devices/lab_pin.sym} 100 670 0 0 {name=l12_0 lab=vin}
N 100 590 100 570 {}
C {devices/lab_pin.sym} 100 570 0 0 {name=l12_1 lab=auxrail_sense}
N 80 620 50 620 {}
C {devices/lab_pin.sym} 50 620 0 0 {name=l12_2 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 480 620 0 0 {name=auxrailrr W=2 L=157.1 mult=1}
N 480 650 480 670 {}
C {devices/lab_pin.sym} 480 670 0 0 {name=l13_0 lab=auxrail}
N 480 590 480 570 {}
C {devices/lab_pin.sym} 480 570 0 0 {name=l13_1 lab=auxrail_sense}
N 460 620 430 620 {}
C {devices/lab_pin.sym} 430 620 0 0 {name=l13_2 lab=vss}
C {sky130_fd_pr/res_high_po.sym} 860 620 0 0 {name=auxrailrb W=2 L=60.3665 mult=1}
N 860 650 860 670 {}
C {devices/lab_pin.sym} 860 670 0 0 {name=l14_0 lab=auxrail_sense}
N 860 590 860 570 {}
C {devices/lab_pin.sym} 860 570 0 0 {name=l14_1 lab=vss}
N 840 620 810 620 {}
C {devices/lab_pin.sym} 810 620 0 0 {name=l14_2 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 1240 620 0 0 {name=auxrailbias W=8 L=2 mult=2 nrd=0.0175 nrs=0.0175 ad=2.32 as=2.32 pd=16.58 ps=16.58}
N 1260 650 1260 670 {}
C {devices/lab_pin.sym} 1260 670 0 0 {name=l15_0 lab=auxrailtail}
N 1220 620 1190 620 {}
C {devices/lab_pin.sym} 1190 620 0 0 {name=l15_1 lab=bias}
N 1260 590 1260 570 {}
C {devices/lab_pin.sym} 1260 570 0 0 {name=l15_2 lab=vhi}
N 1260 620 1305 620 {}
C {devices/lab_pin.sym} 1305 620 0 1 {name=l15_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 800 0 0 {name=auxrailsense W=20 L=1 mult=1 nrd=0.007 nrs=0.007 ad=5.8 as=5.8 pd=40.58 ps=40.58}
N 120 830 120 850 {}
C {devices/lab_pin.sym} 120 850 0 0 {name=l16_0 lab=auxrailmir}
N 80 800 50 800 {}
C {devices/lab_pin.sym} 50 800 0 0 {name=l16_1 lab=auxrail_sense}
N 120 770 120 750 {}
C {devices/lab_pin.sym} 120 750 0 0 {name=l16_2 lab=auxrailtail}
N 120 800 165 800 {}
C {devices/lab_pin.sym} 165 800 0 1 {name=l16_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 800 0 0 {name=auxrailref W=20 L=1 mult=1 nrd=0.007 nrs=0.007 ad=5.8 as=5.8 pd=40.58 ps=40.58}
N 500 830 500 850 {}
C {devices/lab_pin.sym} 500 850 0 0 {name=l17_0 lab=auxrail_g}
N 460 800 430 800 {}
C {devices/lab_pin.sym} 430 800 0 0 {name=l17_1 lab=ref}
N 500 770 500 750 {}
C {devices/lab_pin.sym} 500 750 0 0 {name=l17_2 lab=auxrailtail}
N 500 800 545 800 {}
C {devices/lab_pin.sym} 545 800 0 1 {name=l17_3 lab=vin}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 860 800 0 0 {name=auxrailmir W=4 L=1 mult=1 nrd=0.035 nrs=0.035 ad=1.16 as=1.16 pd=8.58 ps=8.58}
N 880 770 880 750 {}
C {devices/lab_pin.sym} 880 750 0 0 {name=l18_0 lab=auxrailmir}
N 840 800 810 800 {}
C {devices/lab_pin.sym} 810 800 0 0 {name=l18_1 lab=auxrailmir}
N 880 830 880 850 {}
C {devices/lab_pin.sym} 880 850 0 0 {name=l18_2 lab=vlo}
N 880 800 925 800 {}
C {devices/lab_pin.sym} 925 800 0 1 {name=l18_3 lab=vss}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1240 800 0 0 {name=auxrailload W=4 L=1 mult=1 nrd=0.035 nrs=0.035 ad=1.16 as=1.16 pd=8.58 ps=8.58}
N 1260 770 1260 750 {}
C {devices/lab_pin.sym} 1260 750 0 0 {name=l19_0 lab=auxrail_g}
N 1220 800 1190 800 {}
C {devices/lab_pin.sym} 1190 800 0 0 {name=l19_1 lab=auxrailmir}
N 1260 830 1260 850 {}
C {devices/lab_pin.sym} 1260 850 0 0 {name=l19_2 lab=vlo}
N 1260 800 1305 800 {}
C {devices/lab_pin.sym} 1305 800 0 1 {name=l19_3 lab=vss}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 100 980 0 0 {name=auxrailpass W=25 L=0.5 mult=40 nrd=0.0056 nrs=0.0056 ad=7.25 as=7.25 pd=50.58 ps=50.58}
N 120 1010 120 1030 {}
C {devices/lab_pin.sym} 120 1030 0 0 {name=l20_0 lab=auxrail}
N 80 980 50 980 {}
C {devices/lab_pin.sym} 50 980 0 0 {name=l20_1 lab=auxrail_g}
N 120 950 120 930 {}
C {devices/lab_pin.sym} 120 930 0 0 {name=l20_2 lab=vin}
N 120 980 165 980 {}
C {devices/lab_pin.sym} 165 980 0 1 {name=l20_3 lab=vin}
C {sky130_fd_pr/pfet_g5v0d10v5.sym} 480 980 0 0 {name=auxrailoff W=2 L=0.5 mult=1 nrd=0.07 nrs=0.07 ad=0.58 as=0.58 pd=4.58 ps=4.58}
N 500 1010 500 1030 {}
C {devices/lab_pin.sym} 500 1030 0 0 {name=l21_0 lab=auxrail_g}
N 460 980 430 980 {}
C {devices/lab_pin.sym} 430 980 0 0 {name=l21_1 lab=en}
N 500 950 500 930 {}
C {devices/lab_pin.sym} 500 930 0 0 {name=l21_2 lab=vin}
N 500 980 545 980 {}
C {devices/lab_pin.sym} 545 980 0 1 {name=l21_3 lab=vin}
C {sky130_fd_pr/cap_mim_m3_1.sym} 860 980 0 0 {name=auxrailcomp W=30 L=30 MF=1}
N 860 950 860 930 {}
C {devices/lab_pin.sym} 860 930 0 0 {name=l22_0 lab=auxrail_g}
N 860 1010 860 1030 {}
C {devices/lab_pin.sym} 860 1030 0 0 {name=l22_1 lab=auxrail}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1240 980 0 0 {name=auxrailbypass W=50 L=50 MF=12}
N 1240 950 1240 930 {}
C {devices/lab_pin.sym} 1240 930 0 0 {name=l23_0 lab=auxrail}
N 1240 1010 1240 1030 {}
C {devices/lab_pin.sym} 1240 1030 0 0 {name=l23_1 lab=vss}
