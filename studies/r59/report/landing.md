# Elevator transitions in both directions

**Hold all crossings.** The four driven corners stay inside the 629.7 mm envelope. The next useful change is to keep independently braked contacts loaded through a transition. More motor torque cannot recover a wheel that has lifted.

## Two distinct scenarios

The [U.S. Access Board, chapter 4, §§407.4.3–407.4.4](https://www.access-board.gov/ada/chapter/ch04/#40744-leveling) separately addresses platform clearance and automatic leveling. The inch values convert exactly to 31.75 mm horizontal and ±12.70 mm vertical. The **combined-extrema stress case** uses these together. It is hypothetical, neither a surveyed landing nor a universal rule. R58 used the same gap and only 6.35 mm rise. A 2% slope and 0.05 g stop are separate engineering challenges. Positive offset is arrival above departure. Reverse direction at the same offset magnitude changes the sign. Recheck every load and direction because the car can relevel. Reversing which end of the robot leads is another independent variable.

The table gives optimistic minimum uniform grip for each S53 stress calculation, first on level approaches then on 2% uphill for climbing or 2% downhill for descent. Descent compares resisting the drop with an added stop challenge. No passive rolling resistance is credited to braking.

| Leading end | Height magnitude | Climb | Descend under restraint | Descend and stop at 0.05 g |
|---|---:|---:|---:|---:|
| Nose | 6.35 mm | 0.587 / 0.636 | 0.523 / 0.571 | 0.646 / 0.698 |
| Tail | 6.35 mm | 0.697 / 0.749 | 0.423 / 0.469 | 0.539 / 0.588 |
| Nose | 12.70 mm | 0.804 / 0.864 | 0.760 / 0.820 | 0.914 / 0.981 |
| Tail | 12.70 mm | 0.977 / 1.046 | 0.611 / 0.665 | 0.749 / 0.808 |

The S53 row in `pose59.csv` is the parked 5 kg/station, 500 g challenge case from [R58](https://github.com/tysonalcorn/SPARK-1/tree/fbda324c0bbc6fedf0192a90321ec360dd26afb0/studies/r58/S53/studies/s53/out). S54 and G56 raised use their parked L32 comparison masses. G56 raised gives 0.862 nose and 1.047 tail on the 12.70 mm uphill case. See all 144 rows in `elevator.csv`. A negative shortfall is arithmetic surplus in that restricted balance only.

## Model and geometry

The driven tires are nominal Ø140 × 44 mm at X +176/−202, Y ±236 mm. For comparison to R58, the stack model adds the independent equal-height gap sag of 1.82387 mm to the lip. The pair model instead solves the two sharp-corner circle intersections, with zero extra drop when the higher corner is reached while still on the lower flat. It gives 0.04534 mm extra at 6.35 and zero at 12.70. Stacking is a conservative geometric challenge. Force allocation within each geometry is optimistic. Using the pair geometry alone, the S53 nose 12.70 mm climb still needs 0.747 / 0.804.

With effective rise H and radius r, let c = 1 − H/r, s = √(1 − c²), k = μ/1.5. The edge contact supplies at most (kc − s)/(c + ks) tangential force per vertical newton. The other axle supplies k. Solve their weighted sum against 7% resistance plus grade for ascent, or grade plus deceleration for descent. The weight on the trailing climbing axle or leading descending axle comes from pitch balance with a 24 mm adverse CG shift relative to travel direction, first-order pitch on the actual rise and a shortened span of 378 − rs mm. This allows free lateral redistribution and ignores torque and thermal limits, scrub, skew, transient impact, compliance and loss of braking contact. A negative-travel force variable in an uphill optimization does not establish downhill stopping.

The independent S54 two-side equilibrium in `trailing.py` adds ±24 mm lateral and ±2 N·m hinge uncertainty. On the 6.35 mm pair case at 2%, grip 0.60 leaves only 2.59 N on the limiting side. Another 0.193 mm drop consumes that margin. At fixed geometry, changing one variable at a time puts the limit near 6.542 mm rise, 35.415 mm gap, 67.857 mm effective wheel radius or 2.267% grade. These are model breakpoints, never field limits.

## Where the simple force calculation fails

`clearance.py` matches 54 S54 path rows for backup strokes and hinge angles. It extends to both headings, seven approach angles and both signs. The side Ø80 × 30 rollers sit at X58, Y ±198. Their ground clearances are 5 mm S54 and 5.75 mm G56 raised. The central Ø100 × 40 rollers differ in clearance and stroke. The model brackets engagement with center tracks, an early or late 20 mm central face bias, and full rigid flat faces. It cannot represent loaded tread profiles or predict real contact area.

A straight 12.70 mm drop nose first or climb tail first forces overlap at the side rollers if all four drives stay seated. The plane difference is 260 × 12.70 / 378 = 8.735 mm. This consumes clearance plus **3.735 mm S54 or 2.985 mm G56 raised**. A parked clearance check misses this.

In `idle.py`, the robot origin is 150 mm before the low landing edge, the front tires are on the lower flat and the side catches and rear tires remain on the upper flat. The linearized vertical solution with a ±1.10° rocker stop puts only the right rear drive and two passive side rollers in contact. S54 static loads are 203, 500 and 380 N respectively. The lifted treads clear by about 1.19, 5.43 and 3.01 mm. On G56 raised the left front clears by only 0.097 mm and changing the stop to 1.20° changes the contact set. These are counterexamples under stated assumptions, not claims that the same wheels always lift.

If this S54 support set persists at 2% downhill and 0.05 g deceleration, reserving no longitudinal force from unbraked rollers, the 75.85 N braking demand leaves only 104 N normal on the driven tire in the nominal CG projection. A 16.21 N·m yaw imbalance needs 62.36 N lateral reaction across 260 mm. Even allowing free lateral sharing between passive rollers, grip with the 1.5 factor must reach **1.416** at the driven tire. A theoretical second centerline restraint at the same high plane would need at least 42 N extra with lateral support at μ = 0.60. This is a conditional lower bound, not a component rating. The static LP and subsequent stop equilibrium use linear small-angle kinematics, fixed projected CG, ideal stops and no force transients. Real pitch shift, spring rates, stop compliance, wheel countertorque, slide dynamics and deck flexibility require measured force and motion histories.

**Next gate.** Before field use, require an independently reviewed and contained rig with independently rated arrest and inert instrumented supports. Record loaded radius, actual signed profiles, approach yaw, uncertainty, every contact load, stop travel, residual yaw, mounting-face clearance, brake response through power loss and single-path loss in both directions. Resolve unloading and split grip first. A rigid backup that preserves upright posture but removes controlled braking is insufficient. No physical trial is authorized by this study.

## Solid check and paired phases

[Direct BREP check](strike.txt) of S54, S54-K, G56 system and G56 raised found the same B53_arm beam strike with either end leading. At 40.5 mm from the riser the nearest wheel center projects 8.75 mm inside the departure landing. The theoretical wheel-to-edge horizontal reach is only 40.208 mm for a 12.70 mm rise. The tire still clears by 0.168 mm and both passive roller types clear. Yet the beam already overlaps the landing by **113.4 mm³**. This is a sufficient obstruction at the prescribed square attitude. The 6.35 mm witness at that position clears. The separate S54 relief proposal trades away 2 mm of ligament and has no load-path qualification. Neither included chassis has that cut.

[Paired phase audit](pair59.txt) links each S54 ideal-circle force result to the opposite axle at the same X/Y mass errors and hinge torque. At 2% and 12.70 mm magnitude, nose-up gets 17 leading successes but zero trailing, nose-down zero leading and 27 trailing, tail-up 6 and zero, tail-down zero and 18. Thus **0/27 whole pairs** in each heading and sign, even allowing the 34 N·m column. The level case also has zero complete pairs at this magnitude. For 6.35 mm at 2%, the corresponding paired upper bounds are 27, 8, 0 and 27 of 27. The route requires both phases, all intermediate positions and successful braking. The source's highest trailing coefficient column evaluates a trailing subset only. It cannot override failure at the leading contact.

