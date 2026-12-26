# R50 · Fit, service and appearance

## Native and exchange files

G46 input/S46-full.zip, S46 results/S46-full.zip and L25 S46.zip are exact matches. EE47's separately supplied body uses G44_hi and G44_lo where the final S46 uses G46_hi and G46_lo. The A/B/C snapshot cannot be substituted merely because both contain 2,035 bodies. The D overlay uses the exact G46 host and replaces its temporary shells. All 16 non-cover electrical STEP gauges match the S46-D exchange and installed bounds and volumes. The reimported S46 full STEP set contains 1,545 core and 488 skin bodies. The two omissions from the 2,035-body native model are D24_exclusion and S25_dummy. The worst absolute fractional volume difference was 0.00001119. All 702 adjusted head IDs, including the replacement G46 quadrants and their hardware, match in bounds and volume across full and electrical assemblies.

## Service sequence and wiring

The 16 electrical reservations have no detected positive common solid above 0.0001 mm³ when seated. A 54 mm long connector and a 43 mm additional demate allowance are different dimensions. The modeled corridor from |Y| 94 down to 51 is 43 mm. The independent extension to 40 also clears the narrow rectangular tool volume. Neither test includes pulling fingers, plug retention, bend, strain relief or an energized service sequence.

* The modeled gland has a **16 mm square opening**, not a round Ø16 bore. A Ø14 cable can move 1 mm in X and Z simultaneously in this cutout while a real circular bore with 1 mm radial clearance would constrain the resultant. The original 30 offsets span Y along the bore and Z vertically. In the transverse plane +1.01 mm Z already intersects by 0.0698 mm³. A 2 mm shift in either X or Z produces 68.328 mm³ and simultaneous +2/+2 gives 136.656 mm³. A ±2 mm requirement on independent X and Z would need a circular clearance diameter exceeding 19.66 mm before other tolerances. A bare opening is not a sealing or retention design.
* The nearest non-electrical solid to the gland is the tray at 13 mm, and the tail crown is 33.2 mm away. The mating envelope is 23.1 mm from the nearest non-electrical solid. The upper protection sheet has 2 mm nominal clearance above the flags, 4.2 mm below the shell. The shapes cannot supply their own load path. The module bottom is Z209 against shelf top Z208, leaving an unmodeled 1 mm gap. Require an actual restrained insulating support, terminal datum and nonterminal hold-down. The one-post 4.6 kg proxy at 3 g and 1.5 factor gives 18.17 N·m and 0.528 mm beam deflection, before joint and chassis compliance. Compare these movements only in a common displacement model. They are not all in the same direction.
* The modeled upright module height is 101 mm with a shelf lip at Z310. Under a straight vertical lift, the right aft module hits S46_rear and S46_return after 51 mm. The right fore module reaches S25_saddle after 44 mm. Removing the side crowns and listed electrical gauges alone is insufficient. Each M4 post tool intersects a seated module by 2,144.95 mm³. The empty shelf box can translate 350 mm after the modules and M4s are removed. The separate M6 approach also requires clearance through the middle door and P9 rail. Service must be reconsidered before depending on a removable battery. The solver assumed rigid upright boxes and did not explore unsafe tilting, hand support or live disconnection.
* The electrical mass ledger borrows centers for 24 modeled objects from EE47-A, totaling 4.842 kg. [Borrowed-centroid replay](controller-replay.csv) reports exact common volumes when these separate gauges are superimposed on S46-D. The 17 blocked objects weigh 3.029 kg. These figures cannot be added to the mass a second time. No fit is implied for wiring, supports, fasteners or the other allowances. Reallocate and route the full controller group against the H20 before accepting an installed CG.

## Visual and print audit

Compared S46 split and profile CAD images to the earlier long-arm S09 view. The tall torso, amber centered optical ring, navy pod arches over wheels, ivory armor with orange marks, articulated side arm and tray remain recognizable. The S46 protected USB return obscures more of the right-side lead and also blocks vertical battery access. More base machinery is visible from the rear. The small backup roller and rear hardware are real geometry. The iris light, finish masks and omitted covers in inspection images are not independent working parts. The wider next-generation concept is outside this comparison.

Both native variants measure X −282 to 348, Y −346.7 to 283 and Z 0 to 1,219.2 mm. This is a 630 by 629.7 mm footprint. The mast contributes the last 77.85 mm above the 1,141.35 mm crown hardware. The left front and middle crowns rise 4.2 mm to 339, while the tapered left rear maximum rises about 6.57 mm. The reported side-view 833.808 mm of 873 mm cable coverage is an optical projection. The same table reports only 198.509 mm covered from the front. It measures neither enclosure nor anti-snag performance.

| Dry slice subset | Mesh count | Recorded filament | Recorded time | Smallest reported XY margin after 0.5 mm allowance |
|---|---:|---:|---:|---:|
| S46 reference changes | 13 | 797.62 g | 97,085 s | 18.952 mm |
| Split crown replacements | 6 | 743.37 g | 72,291 s | 18.482 mm |
| L25 replacement panels | 4 | 190.55 g | 25,028 s | 45.992 mm |

All 23 mesh hashes match. Independent edge pairing, enclosure volume, triangle counts and extents support the recorded mesh identities. The placement data use the Flashforge Creator 5 Pro, PETG and single-tool T0. No independent reslice, toolpath or physical clearance test occurred. The L25 quadrants replace four Q panels. Do not sum all three rows as an installed job. Require the actual profile, support and brim review, toolhead clearance, captive-fit, seam, thread and heat coupons before any print release.

## L25 alternative

Direct import confirms 48 panel and 24 pickup STEP solids. The largest STEP to native volume discrepancy is 0.00233 mm³ and fractional error below 5×10⁻⁸. A separate rigid-panel check across the Y seam confirms zero hits in 80 near-seat cases and six in 32 larger offsets. The worst replicated seam overlap is 51.53 mm³. This isolates the interacting pair and does not prove the whole service motion. At 0.45 mm guide drift the stated pad envelope reaches 57.5% compression and loss of contact on the other edge. Even the 0.10 mm target is conditional on material, surface and guide measurements. Keep the smaller panel experiment separate from powered yaw.

## L25 exit check

The R42 centerline gauges use diameters 6, 10.5 and 13 mm. Native and STEP versions clear both lateral directions (+Y and −Y) for those diameters and obstruct both X directions. The Ø13 lateral version has nominal 2.5 mm clearance to the actuator envelope. Keep these as internal routing reservations only. Actual terminations, rotary sweep, mounting, bend life and electrical separation remain unresolved.

**Do not count a missed Boolean as clearance.** On the −X run, CadQuery 2.7.0 and OCCT 7.8 reported zero common STEP volume at H9_CP_mast_choke_1 while the native versions gave 9.651, 77.984 and 155.416 mm³. Both gauges report valid solids and matching volumes. The [independent point test](witness.txt) found a point inside both exchange and native gauge and the choke at each size. For Ø13 an example point is (−21.1, 3.799198, 1024.08) mm. The collision is real in the model. [Native and exchange comparison](routes.txt).

