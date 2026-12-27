# SPARK-1 · R72 independent review

**Digital research only.** Keep the 629.7 mm width, 630 mm length, 1,219.2 mm mast tip and expressive eye. The wheel key can now exit a bare rim in exact alignment. The proposed axle still fails the stopping screen. The roller can push a door but loses contact control during passage. A small third battery adds cost and handling risk without a reliable three-hour margin.

This branch preserves the parked reference, BOM and procurement register. The diagnostic models below are alternatives with separate mass and cost ledgers. They do not authorize fabrication, procurement, charging, movement or site operation.

[Open the CAD index](GEOMETRY.md) · [Run the checks](#replay) · [See R71](https://github.com/tysonalcorn/SPARK-1/tree/31c5546669abaa110e116d958226997ec991a9a5/studies/r71) · [Check input identities](sources.csv)

## What changed the decision

| Study | What the review established | Decision |
|---|---|---|
| G71 wheel | The separate broach clears 110 mm of bare axial travel. A 0.010 mm bore offset interferes. With the covers in place the socket obstructs removal. | Retain the bare-fit lesson. Reject the rear pivot for travel. |
| S67 door | Six of 54 courses avoided the sampled exterior hits. All six used the wider opening and one hinge hand. The new tool still hits its own cover in 37 of 41 postures. | Keep ordinary door access as a goal. This contact cannot pull, hand off or recover safely. |
| EE72 power | The two main supplies have different deficits. Adding a protected 24 V cartridge shifts the problem onto an unproven narrow load split. | Retain two low, separately protected spaces. Defer the third cartridge. |
| L49 head | Brake hardware clears the catcher, but moving the output into the catch can remove the belt tension needed to stop. | Reject the powered stage. Retain continuous yaw and the independent eye as goals. |

### The pivot solves one bolt problem and creates another

In the [joint replay](report/beam72.txt), the same adverse wheel load with one missing M6 moves from 13.109 kN on four fasteners to 10.478 kN on six, below the conditional 11.6 kN proof comparison. At the crossmember, loss of one M8 raises the modeled peak from 18.327 to 24.718 kN against 21.2 kN. The two rotation stops share this path. A stronger wheel joint alone cannot retain the assembly. The aluminum bearing register also runs out of brake gap at the edge. A rigid ring gauge does not establish a plier path or elastic ring fit.

The [independent equilibrium solver](report/contact72.py) uses ground-frame reactions and no actuator commands. It matched nine decisions for each of 240 cases. For the 192 sharp-sill cases, 29 passed travel and 16 also passed intact stopping and holding. All 16 were descending. With the right front output free, **zero** met the braking-only screen, even granting unlimited actuator torque and roll articulation in this model. Grip limits, ideal zero-yaw force balance and free rear load sharing still apply. Loss of tire support is a separate failure. Even granting an engaged rigid stop, 48 of 96 mass and disturbance samples fall on or outside the surviving triangle.

These snapshots use a hypothetical 31.75 mm gap with signed 6.35 or 12.70 mm rises, either travel direction, ±2% grades, 0° or ±8° skew and four assumed friction distributions. The [Access Board provisions](https://www.access-board.gov/ada/chapter/ch04/#40744-leveling) describe gap and leveling separately. These combinations are challenges, with no inference about a building or loaded tire. Require independent retained wheel contact, arrest, hold and non-obstructive recovery after a fault before considering a route.

### The leaf reaches the body during an unprotected stop

The [clearance bound](report/closure72.py) uses 12 interior rail points on the folded reference. They were checked against the integrated body separately. The model permits either travel direction within 2°, 60 mm/s translation at the axle midpoint, either hinge, two reveal geometries and 812.8 or 914.4 mm openings. Return from 90° or 110° uses 15.6°/s to 12° and 8°/s thereafter. These are study assumptions. The [closer provisions](https://www.access-board.gov/ada/chapter/ch04/#404281-door-closers-and-gate-closers) do not specify every closing curve.

If control ends before the push-side rail clears the hinge plane, the rail must pass outside the rotating leaf tip. Bound the change in its X and Y coordinates from heading separately, take the most generous starting distance from the hinge, then add the entire translation allowance. Even this gives a **42.04 mm shortfall** in the most favorable case. On pull, even granting the initial opening, the modeled approach remains at least 913.72 mm short of clearing the closing plane. A stop as the rail crosses the hinge plane lets the returning slab reach the body in all 40 aligned courses. Added speed cannot protect a stopped robot.

The [bar return](report/bar72.txt) forces contact in all 60 finite-acceleration cases. The 84 mm wrist offset stays within the provisional transverse limit, yet the two longer extensions exceed it. The [force calculation](report/loads72.txt) leaves at most 139.02 mm to the roller axis at the same contact and a 1.5 factor, even ignoring added mass. A pressure-only roller gives up pull and independent handoff. Preserve the useful arm, gripper and tray.

A credible next test requires a second means of maintaining safe separation during the entire crossing, even when stopped. A separately authorized, existing door operator can be evaluated as a distinct assisted route. It does not prove the manual-door goal. Require both hinge hands, approach, release, unobstructed egress, normal closure and verified latching. Exclude unauthorized, unmeasured or inaccessible routes. No wedging, access bypass or emergency controls.

### Power and service

[Phase replay](report/rails72.txt) covers 228 modeled profiles. Each supply has an independent reserve. A surplus on the upper rail cannot supply the wheel motors.

| Electrical comparison | Mild drive reserve at 3 h | Cold drive reserve at 3 h | Mild drive reserve at 4 h | First mild survey reserve |
|---|---:|---:|---:|---:|
| Two supplies B44 | −112.63 Wh | −269.54 Wh | −372.46 Wh | 119.57 min |
| A24 with conditional parked isolation | −16.16 Wh | −173.06 Wh | −242.91 Wh | 119.57 min |
| T51 with conditional 51 W reassignment | +15.07 Wh | −141.84 Wh | −202.19 Wh | 124.48 min |

With A24, an ideal transfer of 25.81 W leaves just 0.87 Wh on the weakest supply, before real switching losses or uncertainty. In the cold two-second screen, even a zero-watt release coil leaves all three configurations at least 142 W over the modeled available power. [Changing camera compute](report/rails72.txt) saves 12.68 Wh over the survey with 2 W added processing, but costs 10.79 Wh at 5 W. Preserve sensing, camera consent and independent stopping.

**Two unrelated numbers near +15 Wh must remain separate.** T51 above uses the prior drive. G71 estimates +15.08 Wh for a different brake using the old mass and broader parked savings. Applying the EE72 unchanged-drive mass sensitivity removes 29.46 Wh and yields −14.39 Wh. EE72’s narrower isolation assumption gives −22.12 Wh. This [sensitivity](report/cap72.txt) does not predict the replacement motor. The alternative brake also conflicts with the rim and bearing register.

The 24-room, three-floor B44 example requires 3,927.30 Wh before growth over 469.38 minutes. Four precharged sets and three staffed exchanges give a conditional 634.38-minute route at warm capacity with 7, 6, 6 and 5 rooms per leg. Just 0.715% more worst-leg demand consumes its remaining margin. At mild capacity even six four-room legs miss in the tested schedule. This is [staffed fallback](report/route72.txt) only. Retain autonomous planning, authorized room attribution, quality and gap checks, operator stop and export approval as separate acceptance criteria. Report missed rooms and re-establish localization and consent after interruption.

### Weight, cost and home assembly

[BOM arithmetic](report/value72.txt) treats the alternatives separately, with the USD shop scenario included once. Open lines include unresolved or cross-referenced items. Prices are study references or estimates, without landed totals or assurance of supply.

| Scope | Identified USD purchases | Partial USD with shop and materials | Separate currency | Open or shared |
|---|---:|---:|---:|---:|
| B44 | 7,686.31 | 13,685.25–20,475.25 | CNY 9,116 | 85 |
| A24 | 8,410.47 | 15,019.41–22,524.41 | CNY 9,116 | 96 |
| T51 | 8,528.88 | 15,137.82–22,642.82 | CNY 9,116 | 92 |
| G71 motor and pivot substitution | Incomplete | 17,277.03–28,052.03 | EUR 319.96 replaces CNY wheel package | 44 carry and delta lines alone |

The [mass reconciliation](report/mass72.txt) separates B44 electrical 129.745 kg from its 137.145 kg growth comparison. G71 weighs 145.337 kg on that planning basis. A24’s 2.232 kg tray includes the pack, while the full auxiliary allowance adds 4.359 kg. The S67 rollers weigh 194–205 g as tools, or an additional 55–66 g with the original hand removed. These are separate ledgers. Substitution loses hand functions.

Reserve broaching, bearing seats, joint machining and loaded inspection for qualified shops. The axle driver intersects the crossmember, and 26 of 43 staged tool gauges are obstructed after closure. An eventual owner exchange needs independently supported modules and removable covers. The auxiliary tray also needs capture independent of its guide and pan. Neither an exposed axle nor the loose battery receiver constitutes an owner service procedure.

### The catch and brake compete for the same travel

L49 keeps the camera eye responsive independently of continuous head yaw. The [58-body section](L49/studies/l49/side49.step) separates brake and spindle. Both axial directions and the sampled radial directions engage a rigid catch at roughly 1 mm. But a 1 mm center approach shortens the belt path by 1.891 mm. Actual slack depends on pretension and stiffness. At 1 rpm under the upper shock, the [486-case replay](report/neck72.txt) gives 7.283° taut and 11.946° with 1.89 mm lost travel against a provisional 10° budget. Adding 10 ms reduces the allowable play from 1.101 to 0.437 mm. A broken belt disconnects the brake.

The [pinion bearings](report/catch72.txt) are 7 mm apart with 22 mm overhang. At full 2 N·m and the modeled 20-tooth pulley, even zero slack-side tension gives 868 N at the upper bearing against a 710 N static reference. At 110 N pretension the tangent result is 907 N, consistent with the conservative 911 N parallel-span estimate. Changing preload alone cannot solve this. Require a captive output, an independent hold remaining on the load after transmission loss, and measured first-stop performance at low speed, with wear and loss of power. Keep L42 parked.

The [electrical and price check](report/supply72.txt) gives 21.85 W sequenced or 31.14 W direct nominal pickup, and 28.13 W sequenced adverse against a 25 W allocation. Sequencing depends on unverified pulse storage, interlocks and thermal behavior. L49 adds 109 g to its L48 boundary for an incomplete 8.726 kg. The installed comparison identifies USD 771.46 plus EUR 43.23 across 62 priced rows, with 76 open. The illustrative shop and material scenarios take the USD portion to 3,648–8,831. These are replacement scenarios and overlap other ledgers. No powered head is selected.

## Replay

In this directory run `python3 -B report/check.py` for the standard-library replays. Add `--sill --native` for the SciPy and CadQuery checks described in [GEOMETRY.md](GEOMETRY.md). Read [scope.csv](scope.csv) for each original input, digest, included path or omission. All replays are offline. A matching result reproduces a model, including its failures.

