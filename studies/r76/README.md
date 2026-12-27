# R76 · Stationary fit and service review

**Hold for engineering review.** S71-B is the stationary reference. Its parts, hand tools and service paths are digital comparisons. Independent restraint is unresolved. Keep the batteries, host links, cameras and electronics disconnected. No fabrication, purchase, human handling, powered test or operating approval follows from this work.

[Open the local CAD guide](GEOMETRY.md) · [Read the 225-lot comparison](S71/studies/s71/out/BOM76.csv) · [Run the offline checks](report/check.py) · [Review source identities](scope.csv)

S71-B keeps the sculpted 629.7 × 630 mm footprint, 1,219.2 mm antenna height, long folded arm, tray, camera eye, independent gaze and physical shutter. The [station index](report/link76.txt) accounts for 2,389 vehicle occurrences across 57 modules. The research extracts below cover local components only.

## What changed

| Interface | Independent result | What prevents use |
|---|---|---|
| Wheel stations | [All 374 lower identities and 128 joint roles](report/link76.txt) match the station. All nine bodies that obstruct the longer tools occur later in the revised dependency graph. | Twelve distinct holder conflicts remain after closure. Four socket clashes are within those twelve. No demonstrated reaction access or independent capture. |
| Receiver | [Four alternative windows](report/window76.txt) clear 52 centered housing positions. Of 60 offset poses, 28 bind. | The housing clears a 0.05° rotation that the nominal pilot pair cannot accommodate. The station retains the earlier receiver. |
| Connector bay | [17 local shapes](report/d71.txt) agree in both CAD formats. The revised sampled jaw return clears 1,068 positions versus six collisions on 108 straight returns. | [All 68 empty-jaw controls also clear](report/return76.txt). Travel alone cannot demonstrate grip or socket release. Moving the six modeled nut axes vertically by 0.18 mm binds all six. |
| Alternate leads | The [separate EE76 geometry](report/loom76.txt) clears 714 local pairs at rest. The closed hatch obstructs three handles. [J bend geometry](report/bend76.txt) limits the modeled stroke to 16.90–17.53 mm depending on slack. | Seven of 24 late feed samples collide. At ±0.20 mm lateral shift the J guides clear while the mated shells collide. [Small lips](report/pull76.txt) intercept a stationary probe after the modeled free play. No latch, pull-force or retention rating. |
| Offboard witness | [Six normal finger gauges](report/desk76.txt) meet the cover. At 0.22 mm error on each of two axes, four screws contact three plates each. Rear socket poses fit inside the box but the back blocks straight access. | [Thirty-two isolation combinations](report/consent76.txt) prescribe inactive outputs. Only the covered and disconnected state is allowed. No demonstrated enable logic, independent monitoring, fault handling or consent protection. |

## Assembly evidence

Use [sequence.csv](S71/studies/s71/out/sequence.csv) for module dependencies and [assembly.csv](S71/studies/s71/out/assembly.csv) for the occurrence map. Historical ranks in modules.csv differ for 2,141 rows across 49 modules. The revised index puts the 24 rail joints ahead of the wheel housings and obstructions, with two separate transverse keeper comparisons per corner. This only establishes ordering in the model. The [fastener check](report/sequence76.txt) covers 972 dimensional combinations. Neither thread projection nor a catalog hex depth establishes usable thread, preload or retention.

For Kinco 3110700186, the [manufacturer drawing, sheet 1](https://kincorobotics.com/wp-content/uploads/2026/10/CAD-2D-Models-of-iWMC05710-01230-A150-MBDT-V2.2.pdf) gives two Ø6.000–6.020 mm bores. The 78 ±0.1 mm dimension spans the lower pair of M6 fasteners. The [manual, section 2.2.2, printed page 18](https://kincorobotics.com/wp-content/uploads/2026/07/iWMC05606iWMC05710-integrated-servo-wheel-user-manual-20250915.pdf#page=19) shows frame positioning pins before the four motor screws. The six vertical rail bolts per station are separate. Paired pilot true position and positive frame retention need evidence. The [two fixed pilot model](report/pilot76.txt) permits only 0.005 mm of relative pitch error at the nominal 5.995 mm pin and 6.000 mm bore.

The [uncut stock lip](report/profile76.txt) overlaps each modeled housing by 0.704 mm³. The alternate rounded through-window would add 12.17 g across all four receivers at the assumed density. A reach check cannot validate stock thickness, fatigue or alignment. At the higher [sleeve load sensitivity](report/bearing76.txt), the required 518 and 561 MPa exceed the 434 MPa comparison. The factors and ideal areas are screening assumptions only. Sleeve height, washer seating, material certification and actual load sharing remain open.

## Cost and mass boundaries

| Station scope | Partial USD range |
|---|---:|
| 112 USD stock references | 11,921.00–11,953.56 |
| 15 machining allowances | 3,900.00–10,029.00 |
| Four material allowances | 719.14–1,521.14 |
| Identified subtotal | **16,540.14–23,503.70** |

Add the separate references of CNY 9,116, GBP 15.12 and AUD 7.16 once. The [reconciliation](report/station76.txt) leaves 84 unresolved lots, three open machining allocations and four covered lines. Stock availability and pricing tiers are unconfirmed. This is a partial research comparison, with the root parked BOM unchanged.

* [G77 lower stock](report/price76.txt) would cost USD 391.73 versus USD 379.47 in S71-B, a USD 12.26 increase. The prior G75 comparison shows USD 11.78 because its basis predates the shared bolt price update. The upper tube is already counted once. No machining savings credited.
* [EE76](report/overlap76.txt) maps 75 references onto 71 vehicle lots. Six connector and lead references totaling USD 11.26 are included. Four comparison-only materials totaling USD 141.48 and the separate USD 113.12 desk study do not enter the subtotal. The 4 GB and 8 GB Pi cases are mutually exclusive.
* The guide, EE75 cable guides and L52 eye changes total **+74.57 g** over S70. The 4.136 kg cut list is already aboard. S71-B is 128.163 kg with earlier credits, 128.923 kg without them or 131.129 kg with growth assumptions, all without payload. Separate shop equipment and incomplete future motion hardware have no mass credit.

## L53 head comparison

S71-B remains the L52-B station snapshot. The L53 eye tests, like the EE76 harness, are comparisons. The authoritative parked reference remains L42.

* [Eight pivot replacements](report/eye76.txt) save only 0.014 g within rounding. The 5.844642 kg proxy excludes final harness and installation adjustments. All 228 local optical solids read back, including 56 LED gauges. At the combined ±13° corners both modeled axis stops interfere even when the cached screen reports zero **new** overlaps.
* [1,531 distinct nominal poses](report/gaze76.txt) include a 21 × 21 gaze grid at three shutter positions. Independent linkage closure checks agree. [464 nominal-fit samples at 0.043 mm offset and 208 wide-fit samples at 0.051 mm](report/pivot76.txt) use different dimensional assumptions. The nominal 3.075 mm bore and 2.9775 mm journal give 0.04875 mm radial clearance. Applying the wider-fit offset to this nominal solid produces 0.005405 mm³ of overlap per bushing. The indicated size range needs measured alignment, retention and evidence of acceptable selection yield.
* [Local service records](L53/studies/l53/integrated53.csv) show all 42 tool placements clear at the exposed cartridge, nine top approaches obstructed once electronics are present and all 42 blocked after closure. Reaching that first position and independently supporting the head remain unresolved.
* [Camera and indicator model](report/cam76.txt) at 5 V, 1.2 m, 80 °C and 0.10 Ω additional resistance gives 4.75123 V with 200 mA **total**. If 200 mA is the camera alone, the three lamps lower it to 4.74015–4.74257 V against a provisional 4.75 V floor. Confirm the current definition, transient draw, real loop resistance, and independent shutter and indicator behavior before considering any active state. No optical, privacy or supply certification follows.
* [Head costs](report/cost53.txt) cover only USD 594.8929 plus GBP 15.12 and AUD 7.16, with 39 of 98 rows lacking a standalone price. Five new references add USD 148.53 to the earlier head estimate, including USD 140.72 shared with EE76. Counting all five once against S71-B with unchanged allowances would give USD 16,688.67–23,652.23 and the same separate currencies. This is a price sensitivity only.

## Remaining mission limits

The [P05 screen](report/consent76.txt) at 5.10 V, 300 mA, 60 °C and 0.10 Ω added resistance permits 1,141.96 mm of cable. The modeled path with terminal and tail allowances needs at least 1,154.51 mm. That leaves a 12.55 mm deficit even with slack removed. Both 24 V rail limits still need confirmation. The 73 dry connection records and 146 labels are traceability aids only.

The [prior energy study](https://github.com/tysonalcorn/SPARK-1/blob/5176f07fc07155eda017f187a6bbb75f667203f1/studies/r75/report/power75.txt) remains a separate assumption set. It reaches first reserve after 128.6 minutes of the mild 469-minute survey. No endurance credit comes from these stationary revisions. Battery access, charging, independent support and arrest, braking, continuous yaw, door transfer, ordinary elevator crossings and person avoidance remain unresolved.

The goal remains autonomous coverage of authorized rooms on multiple floors. The operator defines consent and scope, can stop the survey and approves export. Ordinary doors must close and latch normally. No bypass, blocked egress or emergency controls. Missed and inaccessible spaces must be reported.
