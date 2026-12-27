# Joint service and doorway findings

## Battery and drive station

The rear pan is 166 mm wide. Layout B has 3.2 mm transverse clearance per side at its nominal drive tail. Reserving 2 mm of translational deviation leaves 1.2 mm there. A different constraint limits the outboard rim. The [stack replay](module68.txt) reproduces 213 positive cases out of 243, only 108 with 1 mm reserve. These are deterministic dimensions without occurrence probabilities.

A constant lateral relocation cannot solve both extremes. Worst rim and passing clearances are −0.05 and −0.15 mm. A 0.05 mm outward shift balances them at −0.10 mm each. The minimum sum on any one unit is 2.5 mm. Even perfect centering of a measured pair would leave only ±0.25 mm for the residual placement error if both gaps need 1 mm. The test grid includes ±0.35 mm. Require actual wheel tail, runout, guide straightness, cable sweep, thermal and load-deflection data before deciding if individual adjustment is viable.

The [native comparison](pan68native.txt) uses EE67's lower pan at 5 mm lift and G66's actual project wheel gauges. Layout A intersects when centered during withdrawal. At 50 mm travel layout B clears the centered and 2 mm shifted pan in nominal geometry. With 1 mm additional tail and 0.35 mm placement toward the pan, the same 2 mm shift produces **162.45 mm³ interference** on the affected side. With 1 mm lateral displacement and 0.35° yaw the stress pose also interferes at 350 mm. Errors are imposed alternatives, not measurements.

The [same-host check](host68native.txt) repeats the 50 mm witness using each host's own pan and wheel solids. S63-P and its two head variants preserve 630 × 629.7 × 1,219.2 mm longitudinal, lateral and vertical spans and all eight service saddles. The overlays change other geometry. No claim of whole-path clearance follows from unchanged bounding dimensions.

## Ordinary unlocked door mock-up

[door68.py](door68.py) takes the parked body bounds, 854 × 44 mm swing leaf, jambs at ±428.4 mm, 900–960 mm handle band and 88° or 90° opening. For a held-open leaf and a straight approach it projects every box onto the path normal. A crossing at lateral offset y occupies the body interval translated by y cos(yaw). This continuous swept-box comparison agrees with all 48 sampled classifications, 36 clear. It screens the geometry of a particular mock-up. It omits people, closer loads and moving contact.

For the push orientation, both hinge sides at zero yaw share an offset interval of 35.52–93.61 mm. Requiring the same offset at −2°, 0° and +2° leaves no common interval, with 64.31 mm lower bound and 63.66 mm upper bound. Per-hinge planning might still work. Pull orientation retains 0.08–63.66 mm under those samples. The envelope is asymmetric about the body datum. A centered wheel track does not center the shell.

The separate grip trace reproduces the intended handle coordinates over 1,092 poses. Four of twelve core-only traces avoid modeled obstacles, all pull cases. Their endpoints are 602–1,211 mm short of the door plane with 75–83° heading error for straight transit. Arm and some trim were excluded in the grip model. **A connected handoff from grasp to transit is missing.** A valid follow-up must include the actual arm, release, backing and turning space, stow, controlled passage, closer motion, sensor coverage and independent stop or disengagement. Require an authorized supervised mock door and mock elevator, no latch defeat, door wedges or obstruction. An unverified route stays unavailable, with missed rooms recorded.
