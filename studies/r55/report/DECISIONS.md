# R55 · What can advance

**Retain the exterior. Keep the base, rotary head and service station on hold.** The next design decision is how the robot remains supported and stops with either front wheel unavailable. Put measured load sharing, positive independent capture and braking on both sides of the load path ahead of further mass savings. Require a solution that also clears the sill under load. Forward ballast alone worsens the failure.

## Which configuration each result describes

| Rear hardware and electrical basis | Head | Loaded kg | Evidence |
|---|---|---:|---|
| Four drive allowances, EE51 coverage | Fixed | 106.223 | Matched mass basis only |
| G51 swivels, EE51 | Fixed | 99.782 | G51 saves 6.439 kg relative to its own corrected 106.221 kg four-drive line |
| G51 swivels, EE52 future | L28 | 103.588 | Electrical mission basis |
| S50-A compact swivels, EE51 | Fixed | 98.811 | Seven STEP partitions and exterior comparison |
| S50-A compact swivels, EE52 fixed | Fixed | 97.564 | Alternate fixed packaging |
| S50-A compact swivels, EE52 future | L28 | 102.617 | Mass sensitivity |
| S50-A compact swivels, EE51 | L29 | 100.356 | Local head fit only |
| S50-A compact swivels, EE52 future | L29 | 100.386 | Arithmetic sensitivity only |

All rows assume 5 kg per powered wheel and include a 500 g test object. These are point estimates with unweighed provisions. The frozen EE52 duty trace uses G51 and the L28 pickup. It cannot establish the electrical performance of S50-A or L29. Applying the fixed electrical saving to L29 silently removes 1.277 kg of future provisions. See the [48-row reconciliation](basis.txt). The L29 head totals 6.157 kg versus the 4.613 kg fixed head or 8.388 kg L28. Its signed 109-row replacement counts the actuator once. Keep the inherited 1.129 kg head allowances separate until wiring, cooling and restraint are weighed.

## CAD, appearance and assembly

* S50-A removes 42 rear parts and two display gauges from the R54 2,335-record G50 alternate and adds 54 parts. The independent [STEP readback](exchange.txt) found 2,345 valid solids, including 493 original panels. The [public replay](commercial.txt) confirms all 493 panel records carry forward unchanged. Inspection of the paired views showed the original ivory, navy and orange pod surfaces, long arm, tray, amber eye, secondary optics and antenna. The small rear wheel remains visible under the pod. The mechanical views omit eight electrical reservations. The companion view shows them protruding above the pod decks. Finished electrical covers, fastening, cooling and tool access remain unresolved. The height includes the mast.
* [S50 geometry](caster.txt) found zero positive-volume hits in 158 new comparisons. Separate substitutions give 2,394 shapes with the L29 head and 390 clear local checks, or 2,332 with fixed EE52 and 70 clear checks. The fixed electrical overlay changes one original lid. These counts do not describe a single jointly tested assembly.
* Each assumed caster has a 76.2 mm wheel with 31.75 mm tread. A 69.311 mm cylindrical swept envelope leaves 1.487 mm at the bracket. At 70.5 mm only 0.298 mm remains and at 72 mm the overlap is 226.42 mm³ per side. The [2.03356.95 listing](https://clarkecasters.com/2-03356-95.html) identifies the 300 lb comparison. Plate, fork, loaded height, bearing play and the 29.369 mm inferred trail need actual dimensions. The load reference gives no independent arrest credit.
* The detached Ø18.5 socket reaches fasteners 2 and 3 at 0° fork orientation and 0 and 1 at 180°. Top paths cross battery hardware after closure. End panels need both captive pairs and heel trim to move together. Ø6.3 driver paths clear, Ø10 touches both door recesses on each side. After assumed support and removal of root screws, the nominal 2.95 mm engagement releases. All 54 part prisms sweep clear from 3.1 to 215 mm. The model does not demonstrate support takeover or allow for real tooling, wires or hand clearance.
* Ø9.92 pilots in Ø10.20 apertures give only 0.14 mm radial allowance. At the farthest station the pure clock limit is 0.1267°. The **full bracket** overlaps the wall by 0.0326 mm³ per side at 0.13°, or 0.1621 mm³ at 0.10° with 0.05 mm translation. Rework the locating pattern for manufacturing variation and independently verify the shear path at the other stations. A nominal slip fit cannot qualify the joint.

## Why the alternatives still fail

[Rear contact comparison](trail.md) separates the 69.36 mm front-loss overrun of S50-A from 68.07 mm after the fixed electrical change. The latter needs 224 N more assist at the project grip and load factor. Moving the S50-A load 47.34 mm forward to meet the assumed grip worsens the continuous-angle loss case by 34 mm. The [single-side brake model](mobility.md) finds no force-and-yaw solution in 15,552 G51 cases. These are static bounds. Wheel loss, anti-tip response, descent, powered holding, independent stopping and thermal duty remain open.

The [WBOT11B specifications](https://www.reemanrobot.com/robot-chassis/circular-robot-chassis/automatic-circular-robot-chassis.html) include equipment and cargo in the 60 kg payload. Removing 225 exact S49F ledger positions leaves 65.357 kg before an adapter. The candidate cylinder also contains a 4 mm cube of retained crossmember across the entire assumed XY placement rectangle, with at least 53.35 mm radial margin to the cylinder edge. This rejects the reserved volume and load case. A vendor cutaway was unavailable.

[Head geometry](mount.txt) places each mechanical stop at ±60°. A further 0.01° overlaps each anvil by 1.508 mm³. Either axial catch starts at 0.70 mm. A stator screw fouls the bridge at 0.23° clock error. A cylindrical drop gauge clears at Ø82 mm and hits at Ø83 mm. Seven early tool samples clear and all seven later paths hit. Both plug paths clear at 67 mm extra reach and hit at 70 mm. [Brake and capture](stop.md) remain unresolved even when travel appears adequate.

[Electrical overlay](join.txt) uses a separate G51 and L29 comparison. Namespacing is necessary because both kits use the ID `rail`, once for a rotor and once for a controller support. Replacing 29 bodies with 32 leaves 2,387 and no positive overlaps among 156 new checks. An aft STEP lid differs from the table by 1.905 mm³ or 6.94 ppm, within the stated numerical check. At +2 mm on both axes only 0.172 mm lid-to-spacer gap remains. At +2.125 mm both lids intersect their spacers. This overlay changes two lids. Its 101.357 kg carries L28 electrical provisions as a placeholder.

The [prior 48 V converter](https://www.tracopower.com/model/tep-200-4818wircmf) comparison needs a nominal setting of at least 46.605 V for 196.8 W at 4.5 A in the low corner, but at most 46.128 V to stay within 48 V in the high corner under the additive L29 model. The separate 24 V proposal gives only 23.76 V at −1% before cable losses. Resolve both limits, output stopping duty and actual yaw energy together. The [three-hour capacity comparison](energy.md) alone cannot support operation.

The [detached R1 fixture](bench.md) carries a different controller tray. Correct the 0.5 g transverse force to 53.46 N. Loss of a rail with an unloaded center yields −11.95 mm margin. A triangular impact sensitivity can exceed the conditional single-fastener proof limit. Hold loading, handling and transfer until an independent foundation and keeper remain effective under loss and misalignment. No fabrication or electrical testing was performed.

