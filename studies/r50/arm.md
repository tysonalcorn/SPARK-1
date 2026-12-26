# R50 · G46 shoulder on S46

**Keep the 80 mm parked reference.** The 90 mm shoulder is a separate packaging and torque comparison. No approved procurement, assembly, service, unsupported handling or motion.

## Direct CAD check

The G46 embedded host and S46 full assembly are byte-identical. The imported 2,035 solids retain the L24 head and 80 mm joint. Removing 40 and installing 44 conversion solids gives 2,039. All 131 conversion-to-retained near pairs have no positive intersection above 0.00001 mm³. The closing face has 1.70 mm to each R9 cap. Motor-to-cup clearance is 0.50 mm. Translating the bare motor +0.49 mm in Z clears the cup, while +0.51 mm intersects it by 9.85 mm³. This sensitivity excludes fastener registration.

**38 of 40 late driver envelopes hit solid material.** All 40 clear at the open, supported root stage. The channel, R9 caps and rims and V25 proximal skin obstruct late access. Retain off-robot sequencing and require separately supported removal, verified clocking, connector route and actual driver access before considering assembly. The output screws project 5.5 mm into ideal 6 mm bores. Drill tips, thread runout and stack tolerance could consume the 0.5 mm margin.

The signed CAD change adds 0.711091 kg with 0.040459 kg net moving link and output screw increment. The 0.10 kg moving torque sensitivity is separate. Parked full reference 103.355238 kg becomes 104.066330 kg. Only the EE47-D alternative changes from 103.593485 to 104.304577 kg at (13.607, −21.515, 356.393) mm. This is a hypothetical mass substitution. G46 parked Z for 80 mm is 339.80370 versus S46 decision 339.81376 mm. Use S46 for the installed ledger.

## Limits that change the decision

[Leadshine HJ2-90](https://www.leadshine.com/robot-detail/HJ2-90F101D24-BK-EC.html) reports 50 N·m at 2,000 motor rpm (19.8 output at 101:1), half at 30 output rpm, 102 peak, 6.1 A rated, and 1.60 kg. Its 88.3 mm length differs from the 94.4 mm G46 maximum gauge. The [A00 drawing](https://store.leadshine.com/cdn/shop/files/HJ2-90F101D24-BK-EC.pdf?v=17203700747360403112) was not accessible for independent confirmation. Keep dimensions, mounting and hot holding performance open.

At X781 and Z930 with 500 g, unfactored gravity is 21.296 N·m using the adverse [G44 mass ledger](https://github.com/tysonalcorn/SPARK-1/blob/c4f210eb489f3f927f8636acbfae4317d58f45b8/studies/g44/results/arm_mass.csv) reduced to three link moments plus G46 root reserve. All G46 shoulder rows add 0.110325 N·m to the prior 80 mm matrix. Its 32.919 N·m level demand exceeds the faster operating point. Rotating the uniform cylinder with its center 23.5 mm beyond the grip and including G45 inserts and screw growth gives about 33.29 N·m. Matrix demand implies 5.31 A at 52% efficiency or 6.91 A at 40%. Static thermal capacity is unknown.

Five degrees free and one stopping gives a factored mean of 191.67 N·m from gravity alone. G46's 197.51 uses six times a demand already including acceleration. Neither bounds impact peaks. At three effective output screws and the assumed 1,200 N preload each, the 50 N·m slip screen needs μ≥0.448. A fully reversing 32.919 N·m transmitted by shank shear gives 70.37 MPa nominal alternating stress at 5.03 mm². Thread concentration, prying, preload scatter, cyclic duty, material endurance and overload data are missing. Require positive torque transfer, independent link and item capture, a separately anchored dummy fixture and qualified fault and endurance evidence.

Run `python -B arm.py` using CadQuery 2.7 beside the two extracted studies. Digital comparisons only.
