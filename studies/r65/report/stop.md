# Stop margin, sill clearance and the consequence of a wider gap

Digital screening only. [Ground data](../S60/studies/s60/out/contact.csv) · [12,960 stop comparisons](stop65.txt) · [inverse torque](trade65.txt) · [sill results](rise65.txt) · [supplier qualifications](vendor65.md).

## Independent torque requirement

The extra S60-B stations improve static equilibrium in this model. A surviving load path still has to brake. I enumerated support planes after each lost road contact and solved the three vertical reactions from barycentric weights at the shifted load line. For zero-yaw allocation I filled the most positive and most negative lever arms first to bound the moment interval at the required 0.10 g force. Controllable contact force uses the smaller of grip and torque divided by 1.5. Fixed spring drag enters at full force up to saturation. These are different control assumptions.

For the 143.458 kg sizing case with a 6 mm gap and ±24 mm horizontal mass shifts, the longitudinal demand is **140.68 N**. At most one auxiliary carries load. Its 50 mm effective radius and ideal 5 N·m give at most 100 N before reserve or grip. No choice of that brake supplies missing road-wheel torque. In the zero road-brake credit case all 72 modeled stops fail. This models a common loss of proven braking authority. It does not predict that every real drive becomes frictionless.

| Available ideal torque | Both sides 0.60 | Right 0.25 | Right 0.08 |
|---|---:|---:|---:|
| 12 N·m road, coasting reserve wheels | 69/72 | 61/72 | 0/72 |
| 12 N·m road, commanded reserve up to 4 | 72/72 | 70/72 | 0/72 |
| 12 N·m road, fixed 4 | 56/72 | 59/72 | 0/72 |
| 12 N·m road, fixed 5 | 40/72 | 49/72 | 0/72 |

Left grip remains 0.60 throughout. At 12 N·m of commanded road capability, an ideal modulated auxiliary needs at least 3.1921 N·m dry or 5.4637 N·m split for this set. With 4 N·m commanded on the auxiliary and uniform 0.60, at least 9.774 N·m per surviving road wheel is needed. These are mathematical thresholds, subject to unproven grip and timing. Operating torque, passive brake torque and independently retained, downstream emergency torque need distinct evidence. For the extended-arm case the split threshold at 12 N·m is 4.9693 N·m. Earlier fixed-spring screens use different control authority.

## Transition versus arrest

The [US Access Board §407.4.3–4](https://www.access-board.gov/ada/chapter/ch04/#40744-leveling) gives separate gap and leveling provisions. Pairing 31.75 mm and ±12.7 mm is a stress study only. Actual route direction, grade, tire, offset and loaded floor geometry must be measured.

The 43,240 sampled poses solve both main tire centers on the two lips, with the 374 mm wheelbase pitched as a rigid member. The reserve wheeled contact must stay above the lips to credit a four-wheel solution. Its height cannot be adjusted in isolation. Re-solving the reserve center X as well as Z gives an approximately **11.06 mm** minimum gap at 2 mm tire radius reduction, before tolerance. At a 6 mm gap it enters the floor envelope prematurely. At a 0.5 mm stopping stroke the worst work-average estimate rises from about 7.83 kN to 13.67 kN as the gap increases. The outboard reaction at 11.06 mm is about 9.16 kN versus the 6.55 kN bearing reference, even before impact amplification. At 2 mm stroke the work-average falls to 4.20 kN but a linear peak sensitivity leaves only 1.16 static rating ratio.

The S60 force table separately records 0/864 feasible two-axle transitions for each layout after right-front torque loss, even with peak credit. This is a count audit of the original solver output. It is not derived from the stop equations. A crossing failure requires a controlled stop and a clear exit strategy. It does not imply that the robot must continue over a failed drive.

A stronger spring or larger gap alone misses the problem. Compare support that retains the original braked contact or transfers load without free drop. Keep stowed transit and positive stationary arm support separate. Validate wheel displacement, preload, brake application delay, loss of shaft torque, full contact loss, yaw and power loss using a separately restrained instrumented rig before considering any travel. No route, door, elevator or manipulator operation is authorized.
