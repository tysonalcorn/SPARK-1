# SPARK-1 · G48 narrow body

**Keep the 630 mm design target for review.** The alternate layout carries the same two 48 V, 30 Ah pack reservations as G47 in a 629.7 mm envelope. Rolling the traction pack onto its long edge makes room for the long folded arm and tray without an 84.7 mm width increase. This shifts the center of mass up 2.92 mm and 7.23 mm toward the arm side. Pack orientation, cooling, wiring and safe stops still need evidence. Keep the body independently supported, with the arm captured and the power system absent. This is a digital study only.

![Narrow G48 and a same-scale front comparison with G47](results/G48.png)

The larger 90 mm shoulder, recessed pod screws, split covers, wheel guards, single long folding arm, jaw and usable tray are physical CAD features. The two front views share scale. Mast tip is at 1,219.2 mm and crown hardware near 1,141.35 mm. The service tower and blocky ends of the battery cowls are real space claims. They still need industrial design review. A geometry gauge for a harness, motor or connector cannot establish component fit.

| Measured or modeled quantity | G47 wide | G48 narrow |
|---|---:|---:|
| Stowed width × length, mm | 714.4 × 630 | 629.7 × 630 |
| Parked mass, kg | 106.657 | 105.242 |
| Parked CG X, Y, Z, mm | 9.49, −15.09, 351.26 | 9.22, −22.32, 354.18 |
| Per side left in a 32 in opening at sampled ±5°, after 25 mm allowance | 3.87 mm | 46.31 mm |
| Same test at sampled ±10° | −15.91 mm | 23.92 mm |
| Full turn, pivot centered, with 25 mm each side | 1,023.78 mm | 1,023.78 mm |

A second, conservative [occurrence-box comparison](results/box_door.csv) reproduces the independent G47 result of **1.55 mm** beyond allowance at the fixed chassis origin and 5° yaw. At 6° the wide margin goes negative by 2.71 mm. For G48 the worse sign at 5° leaves 15.90 mm on the original centerline or 45.67 mm with +30 mm bias. This screen uses every occurrence's rectangular extrema about X0. The table uses the actual projected tessellation and one optimized track about X−13. Preserve both, with the more restrictive value governing any proposal.

The larger shell earns no energy credit for these same cells. The 107.467 kg B52 electrical case separately exceeds the illustrative 11.6 kN single-screw comparison by about 12 N on the wide pod. A 52 V variant would be a new hardware and electrical study. Both body widths retain the same 378 mm wheelbase and 472 mm track. Extra shell width alone buys no support span. The 110 kg comparison leaves 4.76 kg on paper. That figure does not include a proven secondary arm restraint, battery handling system or all wiring.

### Door and elevator route

Use measured clear openings and mapped obstacles at each site. The [US Access Board door guide](https://www.access-board.gov/ada/guides/chapter-4-entrances-doors-and-gates/) measures 32 in clear with the door open 90°. A passage more than 24 in deep generally calls for 36 in width. Typical forward manual approaches also consume 60 in pull-side depth and 18 in latch clearance, or 48 in push-side depth with another 12 in latch clearance for a closer plus latch. These human clearances remain available for people. They confer no robot access right.

* X forward, Y left, Z up, in mm. The parked hull spans Y −346.7 to +283.0. Centering its **geometry** on an open doorway calls for a +31.85 mm shift of the chassis datum. At 0° this gives 91.55 mm on each side. A single track for the 0°, ±2°, ±5° samples needs +29.89 mm bias for G48. The separate S47 narrow assembly has 48.90 mm residual on the same test. The table assumes that lateral tracking can be maintained.
* A differential drive pointed 5° away from the desired track keeps drifting. With optimized starting bias, 100 mm jamb depth, the actual projected hull and 25 mm per side, G48 has 15.69 mm left per side at +5°. A 70 mm protruding bar consumes that margin and leaves −19.31 mm. An 88° leaf without a bar leaves just 1.12 mm, below a further 2 mm geometry allowance. The 44.45 mm slab and 70 mm projection are test obstacles. Measure actual hinges, stops, closer sweep, bar, lever and jamb.
* At pivot (−13, 0) a sampled 90° change of heading needs 869.80 × 810.34 mm before allowances. A 36 in square is short by 5.4 mm along the longer dimension with 25 mm on each side. The tray sets the full turn. At a hypothetical 60 mm/s, just the straight jamb passage takes 13.0 s or 25.25 s for the longer full-leaf envelope. These are alternative geometric times, without sensing, manipulation or stopping. They are not additive mission charges.
* Projected hull calculations use OCC tessellation and convex support in [hull.py](hull.py) and [route.py](route.py). A quarter-degree turn grid misses at most 1.07 mm of arc to the nearest sample at the maximum radius. Reserve at least another 2 mm for geometric sampling, then account separately for compliance, tracking, speed, people and stopping. The folded envelope does not represent the deployed arm or a moving door.

The eventually intended task is ordinary, authorized passage only. No simultaneous arm force and travel, live tether motion, autonomous access, door hold or elevator use has been cleared. No defeated access control, wedging, emergency controls, occupied pinch zones or blocked egress. Stop and report an inaccessible route if resistance, closing time, controls or visibility are uncertain. Future guarded mock-ups must include both approach directions, normal lever and push-bar release, complete passage, motion interruption, an unobstructed self-close and latch, normal call and floor buttons, door timing, sill gaps and missed stops. The 22.2 N interior opening comparison excludes latch actuation and does not establish a fire-door force limit.

### Coordination with S47

The 2,113-body S47 narrow model is an alternative reference. It uses an H20 upper pack and four small traction modules. Its ledger is 104.497 kg. G48 is about 0.75 kg higher as a **whole design**, with different controller, head, battery and pod assumptions. Do not subtract those ledgers as a like-for-like battery mass change. Keep the G47-derived parked geometry and the G48 bay replacements together. In the [skin comparison](results/skin_pairs.csv), overlaying S47's upper wheel crowns and trim onto G48 creates 99 interferences in 176 close pairs, all on the 16 S47-only W9 parts. These are incompatible **alternative** surfaces. None of the 16 is installed in G48. The shared lower wheel doors and halo remain in the narrow study. The new rounded upper surfaces need their own appearance and guard review. Do not layer skins, hide the tray, or delete a support for appearance.

The stored sleeve is also an obstacle. The [negative one-degree shoulder index](results/index_option.brep) is an independently inspectable supersession study. It gives 12.25 mm gap to the sleeve in place of 4.24 mm. The illustrated parked assembly still uses the original angle. See [stow and motor boundaries](LIMITS.md).

### What the battery change buys

Using [EE48 duty rows](input/mission.csv), each pack serves a separate load. B48 at 0.12 Ω phase sensitivity, elastic contact and stress duty gives the following peak per-pack use. These figures are inherited electrical comparisons, not an endurance rerun at G48 mass. U supplies the upper body and D supplies traction. Neither pack lends unused capacity to the other.

| Route | U Ah | D Ah | Against 15.6 Ah each at 52% available |
|---|---:|---:|---|
| Three hours | 12.949 | 13.332 | Energy passes |
| Four hours | 17.214 | 17.814 | Both miss |
| 469.38 min continuous survey | 40.656 | 34.851 | Both miss |
| Three survey segments | 16.754 | 13.758 | U misses |
| Three survey segments plus separate desk segment | 15.025 | 13.815 | Energy only, attended continuation |

Four hours would leave only 0.186 Ah on D even at 18 Ah available. The B52 comparison takes 12.12 Ah on D at three hours but requires different validation and is outside this drawing. The two 20 Ah comparison packs save 3.5 kg and $210 in [EE48 choices](input/choices.csv) but miss stressed three-hour use even at 12 Ah each. The survey point drops to 39.826 V against 40 V. Energy arithmetic cannot clear that electrical failure or authorize charging. The smaller footprint already holds 30 Ah pack reservations. Reconsider width only if supplier-approved orientation, heat, protective hardware, leads and service cannot be reconciled, with the route penalty explicitly accepted.

### Review files

- [Assembly, inspection and retention](ASSEMBLY.md) and [mechanical limits](LIMITS.md)
- [Complete parked BREP](results/vehicle.brep) with [ordered occurrence bounds](results/vehicle.csv), including explicit study reserves
- [Mechanical comparison register](delta.csv) excluding every row from canonical procurement
- [Replay and audit](REPLAY.md), [step reimports](results/qa.csv), [door cases](results/aperture.csv) and [load replacements](results/replace_mass.csv)

Original project study under MIT. External technical data remains with its owners. No release for purchase, fabrication, installation, transport, power or operation.
