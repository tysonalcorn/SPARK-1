# Geometry and acceptance checks

The calculations use the [S30 register](../../cad/parts.csv), the ordered original boundary representations and the public validation tables. Coordinates are in mm, with +X forward, +Y left and +Z up. The drive axle midpoint is (−8, 0) in plan. All 2,033 registered occurrences participate in the parked screen, including keep-out volumes. The projected bounds are X −257 to +348, Y −346.7 to +283 and Z 0 to 1,219.2. A deployed mast, roaming caster envelope, harness motion, people and localization error need separate space. The extra 50 mm used here is an illustrative geometric allowance with no safety rating.

## Pull, push and grip

[Stow](stow.py) starts from a closed 900 × 2,100 × 40 leaf hinged at (450, 587). For a pull angle θ a collision with a box requires both Xmax ≥ 450 − 900 sin θ and (450 − Xmax) cos θ ≤ (587 − Ymin) sin θ. Sort those lower bounds, then check the first possible part against the actual rotated solid. This brackets the first parked hit between 6.50750359° and 6.508° with a 0.00639589 mm³ witness at the upper end. The 7° [view](results/doors.csv) makes the pan clash easier to see.

* The bolted yoke already conflicts at 0.01° of hypothetical lift or 0.01 mm of rearward motion. Even without the T28 hardware its hatch contacts are bounded at 2.32–2.33 mm rearward or 10.084–10.1° rotation about a hypothetical axis through X154 Z453. The pan at 60° overlaps a finger, two service shapes and the front shell. The chassis has no such pivot.
* The [omission list](results/stow.csv) removes 32 tray and yoke bodies and 14 interface bodies in a counterfactual workshop comparison. The four sleeves would need independent capture before their fasteners could leave. A separate 90 mm sleeve-only sweep finds 1.099 mm nominal at the hatch. The knobs still project 11 mm. With all 46 omitted, the next hit is the right pod crown between 9.64059437° and 9.642°. At 10° the crown and pod door already overlap by 248.40 and 241.27 mm³. There is no safe removal sequence implied by omission.
* [Manual approach](manual.py) compares 80 stationary poses. In the alternative starting pose the hinge is at (680, 472) in body coordinates. No translation occurs under load. For all parked boxes the signed lower bound (680 − Xmax) cos θ − (472 − Ymin) sin θ decreases for 0–18°. At 18° the minimum is 66.683 mm. Above Z1005 the corresponding high-slice bound exceeds 298 mm before subtracting the 60 mm lever projection. The [parked table](results/manual.csv) falls to 36.31 mm at 20°. A negative bound alone cannot prove interference.

The mock lever spans radii 710–830 at Z1005–1027. The return occupies the outer 20 mm. A point in the Y −263 plane on the 60 mm offset face would need radius (735 + 60 sin θ) / cos θ for the setback pull and (735 − 60 sin θ) / cos θ for a stationary push with hinge at (450,472). The pull point leaves the clear band at 21°. Even granting unrestricted sliding on a long [push bar](results/bar.csv), the level-hand wrist exceeds 315 + 305 mm at the 26° sample. At 30° the deficit is 63.81 mm. This is a different, more favorable comparison than tracking a fixed 850 mm radius at the original hinge.

[Grip](grab.py) tests the actual two open fingers, palm, bridge and output plate against the leaf, lever and return. In the 56 mm gap the upper finger just rests on the top of the 22 mm thick grip. An imposed 0.05 mm overlap gives 15.75 mm³. In [135 pair checks](results/lever.csv) the open hand can retreat 85 mm with no penetration. The non-finger parts stay behind X620, both fingers stay clear of the return in Y and the finger lands remain above or below the grip. The lever can slip out even between the sampled positions. Contact from above does not support a pull.

[Partial following](partial.py) places a horizontal bar externally at 37 angles through 18° with a fixed chassis. The tracking reference is the grip mid-depth at 49 mm, 115 mm ahead of the wrist at Z999. The script checks the two actual fingers, bridge and palm against the lever and return at every pose, plus conservative moving-box distances to the leaf. [Poses](results/partial.csv) include a 0.05 mm downward witness. The minimum lower bound to the plane is 23.1565 mm, below the study allowance. Other wrist features, grip actuation, lever rotation, stops, joint limits, contact during deployment and arm compliance are unproved. The recorded 22.2 N moments are the example normal contribution at the contact reference, with pitch about shoulder height. They omit gravity, link inertia, latch force and gripper reactions.

### Why turning the parked body cannot fix this lever

[Strip](strip.py) relaxes the grip to **any point** on the entire rectangular lever at radius r from 710 to 830 and offset d from 38 to 60, including the outer 20 mm of the grip. This bound excludes the perpendicular return at offsets below 38 mm. For sign s equal to −1 for pull or +1 for push the plan coordinates are (−d cos θ + s r sin θ, r cos θ + s d sin θ) with the second axis down the closed leaf. Choose r and d independently at the start, midpoint and end. Both S30 fingers remain inside the same 38 mm strip at every pitch angle. Rotating the whole robot once can change its orientation but cannot widen that strip.

The least width of a triangle is its least altitude. Twice oriented area is affine in each of the six independent variables. Side lengths are convex in them. Testing the 64 extreme combinations therefore bounds the minimum signed double area from below and every length from above. For a 90° swing the ratio 133,804.31 mm² / 1,191.371 mm gives a conservative 112.31 mm lower bound. At 75° the bound already reaches 43.18 mm. [Both directions](results/strip.csv) fail. Where the area bound goes negative the screen is inconclusive. This result applies to continued finger contact on this particular grip. It does not cover switching to a different surface, releasing early, a different lever, a much longer bar or an independent lateral degree of freedom.

## Buttons and regular door operators

The three pitch axes in X,Z are (−12.6,930), (−145.7247524,644.5130471) and (154.6416122,697.4757413). [Kinematics](motion.py) starts at absolute angles −115°, 10°, −76°. With the hand level the leading flat on the upper finger is at wrist + (136,32), Y −277.5. The [mock controls](controls.py) use a local 254 × 254 × 20 backing with face X462 and 3 mm of travel from X450. The Ø25 button engages one 9 × 8 land. The 100 × 100 paddle at Y −263 Z1035 engages four. The [terminal contacts](results/contact.csv) have zero nominal positive overlap. Nudging each control back toward the hand by 0.05 gives 3.6 and 14.4 mm³.

A direct blend toward the high controls sweeps the fingers to X471.305 and X538.622. Both would pass the wall plane. The alternative [samples](results/reach.csv) unfold toward X405 Z1067 before rising, then extend and press. Retracing uses the same geometry. No joint timing, forces, continuous collision certificate, actuator travel, wiring or collision with adjacent buttons is established.

* [Split](split.py) partitions three one-piece envelope gauges into a case and rotating mouth, conserving volume. The [radial seams](results/split.csv) at 32, 27 and 20.625 mm keep at least 2.25, 2.25 and 0.625 mm from the respective nominal fastener envelopes. These are analytical partitions of original project geometry. They do not define vendor internals, allowable loads or real seam clearances.
* 87 original moving shapes plus three sectors are screened using oriented XZ rectangles and Y overlap. Fixed shapes entirely above Y −220 or below Z450 are excluded after bounding moving extents. [Pair tests](gate.py) check output mouths and fasteners inside full swept cylinders against the opposite group. Other selected pairs use an adaptive angular step of 0.8 times the CAD distance divided by the maximum rotation radius. The distance bound therefore spends at most 80% of the sampled gap over that subinterval.
* [Control pairs](results/pairs.csv) and [lever pairs](results/partial_pairs.csv) are separate. The intervals apply only to selected pairs from the sampled poses. Zero gap on a covering cylinder means no running-clearance credit. A clear screen cannot release the arm. [View order](results/controls.csv) identifies the isolated sectors, paddle, high button and joint partitions. [Grip order](results/grip.csv) identifies two poses of the same open hand.

The control route selected 188 distinct pairs, 176 using sector coverage. The partial lever trace selected 170 pairs, including two additional wrist-to-hand interval checks. Each set has 78 zero bounds and a smallest adaptive interval bound of 0.39051 mm. Those results retain the clearance hold.

## Crossing, stopping and returning

[Corridor](corridor.py) uses **world** coordinates with the opening at X0 from Y −450 to +450. The separate wall plate is at X −12 Y −1063, matching the local X450 Y −263 face at axle (−470,−800). This comparison requires a building's existing ordinary powered operator with an independently verified open interval. No part of the arm keeps the leaf open. It models one direction and an empty space, without assuming a usable reverse-side operator.

* During control contact the drive remains inhibited and the entire arm stays to the right of the parked body's leftmost edge. The modeled sweep radius about the hinge is √(900² + 100²) = 905.54 mm including a 60 mm projection beyond the leaf thickness. The body stays 61.46 mm beyond that sweep laterally during contact and reverse. Full folding and independent confirmation are required before considering any travel.
* The [seven state comparison](results/route.csv) assumes space for an axle-centered 488.152 mm turn radius. Two right-angle changes place the axle at Y −18.15 for a straight crossing. With the leaf fully open the [plan margins](results/portal.csv) are 85.15 mm per side. At 87° the left side drops to 38.18 mm. At the far end even the back of the body clears the full swing by 195.46 mm. Check jambs, parallel walls, both room approaches, actual occupied width and safe retreat separately.
* [Lower times](results/timing.csv) exclude acceleration, folding, opening verification and fault response. At 60 mm/s and 10°/s, 4,701.85 mm and 180° require 96.36 s after stow. The 41.93 s full-swing exposure is part of that comparison. The reverse time assumes symmetric space and speed only. A building that cannot guarantee enough time and a safe exit is inaccessible by this method. Never rely on occupancy sensors or a closer delay to force more time.
* In an 815 mm elevator opening the aligned parked shape has 92.65 mm per side at axle Y +31.85. The lower crossing time for a zero-depth gate at 60 mm/s is 11.75 s with 50 mm each end. A real landing has two doors, depth, gap, possible misleveling and passengers. Recheck any larger occupied width. A 680 mm occupied requirement would have just 17.5 mm remaining per side after a 50 mm allowance. Waiting and folding affect multi-floor energy, reset and return budgets. Count the route distance only once when combining mission estimates.

[Reactions](reactions.py) treats contact as a horizontal external force at local X450, with no motor torque, caster scrub or contact-patch yaw credit. This is a sensitivity at one station. It does not qualify the setback motion. Door Y is −263 and Z is 1,016. The button Y is −277.5. For wheel half-track b = 236 mm the longitudinal forces are (−Fx ± Mz/b)/2. Wheel torque is 70.5 mm times absolute wheel force. The 2 and 5 N button comparisons require up to 0.153 and 0.383 N·m respectively before factors. At 22.2 N aligned push, yaw is −5.839 N·m and the wheels must react in opposite directions. Losing one path leaves 0.599 or 11.078 N·m unbalanced even granting full force balance. Oblique 22.2 N contacts reach 2.244 N·m per wheel, or 3.366 with a comparison factor of 1.5. No brake, grip or combined arm capacity follows from these values.

The [load table](results/reactions.csv) includes 64.367 and 74.654 kg estimates, including the prior 29 g sleeve allowance. Remaining mass beyond the supported ledger is placed at the axle. Each row tests five planar centers of mass, with nominal and ±40 X, ±20 Y corners. Caster fore/aft spans from the axle are 158 or 98 mm. Drive fractions are 50%, 70% and 90%. A negative support split rejects that distribution. A negative polygon margin is stronger evidence against stability at that offset. Of 2,880 splits, 1,429 fail, 112 of 576 rows support all five, and 24 rows have a negative worst margin down to −7.133 N·m. The friction estimate applies only to valid splits. For equal per-wheel limits of 1, 2 and 3 N·m respectively, 336, 144 and 72 rows exceed the limit before any safety factor.

**Structural veto.** The [carrier](../../validation/heels.csv) still requires 17.517 kN per M6 under ideal sharing against 16.7 kN conditional proof. The prior 8 mm M8 seat gauge has zero bottoming reserve. At the heavier mass, 70% drive support and a 6.35 mm sharp step the factored isolated wheel moment 1.5 × 0.70 × mg/2 × √(2Rh − h²) is 11.24 N·m for R = 70.5 mm. The [Nanotec WD14030-4226-50-E3 comparison](https://www.nanotec.com/us/en/products/11119-wd14030-4226-50-e3) is 10.63 N·m. Validate the exact pilot and thread drawing, positively supported wheel load path, clamping, fasteners, proof, fatigue, ground reactions, traction, differential braking and one-path loss before any mobile test. Loading both contacts equally understates some cases.

The [U.S. Access Board entrance guide](https://www.access-board.gov/ada/guides/chapter-4-entrances-doors-and-gates/) distinguishes the 5 lbf interior opening criterion from latch forces, exterior and fire-door conditions. It gives no usable rating for this arm. Measure the specific authorized hardware, actual resistance over travel and loss-of-contact behavior on an independently restrained mock. Unexpected resistance, locks, people or failed supervision must cause refusal with a safe release. The [elevator guide](https://www.access-board.gov/ada/guides/chapter-4-elevators-and-platform-lifts/) informs the button study. Site-specific geometry, ordinary controls, floor confirmation, sill, safe timing and recovery remain independent gates.

## Battery cover interface for electrical review

The optional [cover diagnostic](guard.py) uses the exact 25 original EE32 box definitions. It replaces 44 old battery records, keeps 1,989 other S30 bodies, then compares the closed body to a model omitting only T8_L1_leaf, T8_L1_rear_L and T8_L1_rear_R. The cassette does not move. The opposite cover remains shut. [Five inspection views](results/guards.zip) and [their order](results/guards.csv) show the swept boxes and nearby obstacles. Positive volume is checked against all candidates including the seat. Only intended seating contact is exempted from the distance column.

| [Straight +X gauge](results/travel.csv) | Charge at X127 Y81 Z284 | Service at X30 Y81 Z336 |
|---|---:|---:|
| Plug intersects closed cover, mm³ | 5,460 | 8,372 |
| Cover sweep intersects retained front skin, mm³ | 2,105.84 | 3,229.2 |
| Cover sweep to X387, modeled skins off, mm | 3 | 6 |
| Same, 1.2 mm extra on every Y and Z side, mm | 1.8 | 4.8 |
| Full plug gauge to X310 after transfer, mm | 0 | 4 |
| Full gauge with same extra growth | 136.32 mm³ clash | 2.8 mm gap |

The compact charge gauge is Y63–99 Z269–299. It leaves 3 mm to J24_returnL0 at nominal and 1.8 mm with 1.2 mm growth. At 3.2 mm growth that gauge and the charge cover sweep both clash. The study measures straight corridors through the closed-cover positions. The sweep reaches a hypothetical detached position at X380–387. A parked cover there would remain in the way of a longer handle. A real independent insulated carrier, positive engagement before release, protected transfer away, latching proof, touch-safe shielding and validated interlock are still required. No hands, fastener or tool paths, cable bending or insulation margins have been credited. Preserve the cassette and guard holds, including the separate aft screw, elevated service guard and rear tool conflicts under a 1.2 mm adverse shift. No charging, exposure of live contacts or pack withdrawal.

## Replay

Use Python 3.12, CadQuery 2.7.0 and NumPy 2.3.5, with assertions enabled and fresh output directories. From the project root run

```sh
python -B tools/check.py
python -B tools/loads.py
python -B studies/g34/verify.py
python -B studies/g34/build.py check-g34
python -B studies/g34/verify.py check-g34
```

[Build](build.py) checks input hashes, recreates the main CSV evidence, draws the [plan](plate.py) and produces three inspection archives. [Model](model.py) pins inputs and requests serial CAD Booleans. [Exchange](exchange.py) reopens every exported STEP and BREP in order, checking validity, volume within 0.01 mm³ and bounds within 0.002 mm. Use the view and index columns in each archive. These are inspection subsets with repeated instances and alternative positions. Do not count them as assemblies or print jobs.

When the original EE32 cassette input is present, reproduce the fourth archive and travel table separately with

```sh
python -B studies/g34/guard.py hardware/electrical/distribution32/cassette.csv check-guards
```

An absent input leaves that optional comparison unreproduced. A mismatched input stops the check. No data is fetched. The [project license](../../LICENSE) covers original work. See [third-party notices](../../THIRD_PARTY_NOTICES.md). The inspection files use original simplified shapes only.
