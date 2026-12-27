<!-- SPDX-License-Identifier: MIT -->
# R69 · Wheel station and harness interference

**Reject both inherited cable routes for G67.** The exact G67 station and right-front STEP files reimported as 61 and 62 valid solids respectively. All 246 occurrences in the replacement BREP passed bounds and volume comparisons. These are overlapping views. No connector, load rating or full-body fit is qualified.

## A missed interference

The 16 EE68 `final_B.step` shapes in G67 are byte-identical to the earlier EE68 route. Intersecting those with G67 `candidate.brep` reproduced 11 positive pairs among 92 bounding-box candidates. The later EE68 `egress_B.step` gave 9 among 90, removing two plug-to-rail clashes. Both still overlap motors, brake screws and inboard plates.

**Count at least 12 and 10 respectively.** In each case the Boolean intersection of LBm and LB_inboard returned zero in both orders. Yet the point (−178, 168.25, 36.5) mm was inside both solids, 0.25 mm from the nearest face on each. A 0.2 mm cube centered there intersected each separately in its entire 0.008 mm³ volume. Its half diagonal is only 0.1733 mm. The mirrored right-side Boolean returned 42.13 mm³. Do not assign that volume to the left.

These are separate CadQuery 2.7.0 observations on frozen geometry. EE68 review SHA-256 `f2251992230b8fb5c5ce4f36c1487ed61cd837287249bf69457e96f19405b890`. No CAD assets are bundled in this replay.

## Service and tolerances

Run `python3 -B fit69.py PATH_TO_G67_RESULTS` for the numerical checks on `loom.csv`, `drivers.csv`, `tolerance.csv` and `mount_tolerance.csv`. The script checks the exported table values and witness arithmetic only.

* All 12 rear plug reservations overlap the battery corridor across the three expansion cases. Three extended top approaches are blocked. Require positive independent support, a new keyed exit with accessible release and a collision-free removal sequence before accepting a serviceable module.
* Only 15 of 64 extreme stacks satisfy 0–0.20 mm endplay. Two bind and 47 exceed the upper bound. The full span of 0.78 mm rules out fixing all combinations by one constant shim adjustment. Verify measured fits and ring seating. No statistical yield follows.
* Worst modeled lead reserve is 0.13 mm before strain relief. Motor screw bottom reserve reaches 0.15 mm. Verify actual lead, fastener and blind-hole geometry. Keep fabrication and power on hold.
