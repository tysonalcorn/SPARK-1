<!-- SPDX-License-Identifier: MIT -->
# G68 · Separate movement, holding and fault stopping

**Reject the 5.5 N·m brake in this station.** On the 144.748 kg heavy sensitivity, a rigid 75 mm wheel, a 31.75 mm gap, a 6.35 mm rise and +2% grade, even an intact static hold at the leading axle requires **at least 9.996 N·m per brake** when ignoring lateral balance. With the right front brake unavailable the relaxed requirement rises to **13.512 N·m**. The corresponding side-balanced solutions require 10.716 and 18.147. This is a sensitivity case, distinct from the EE69 costed mass.

[Independent moment bound](contact69.py) resolves the two axle reactions from the contact geometry, eliminates vertical reactions, includes the 1.5 load factor and allows perfectly favorable sharing. It then checks the tabulated values against the bound. [Counts](contact69.txt) pair all 8,844 exported phase entries and reconcile all 130 summary rows. These are an audit of conditional optimization results. No dynamic tire test or new full solver is implied.

| Heavy case, one unavailable brake | Uniform grip ideal | Uniform capped at 5.5 N·m | Split grip ideal |
|---|---:|---:|---:|
| Smooth | 48/48 | 48/48 | 24/24 |
| 10 × 1 mm joint | 96/96 | 52/96 | 35/48 |
| 31.75 × 6.35 mm | 23/96 | 0/96 | 0/48 |
| 31.75 × 12.70 mm | 0/96 | 0/96 | 0/48 |

Uniform pools 0.6 and 0.8. Split is 0.6 left and 0.2 right. Both axle phases must work for the same scenario. Ideal assumes controllable reactions with the stipulated sign and deceleration constraints, without a brake torque ceiling. Spring response and seizure are separate problems. At the 6.35 mm reference, 21/24 uniform powered traversals meet the 24 N·m index yet 0/24 four-brake holds meet 5.5 N·m. With a front or rear wheel seized, the earlier [moving-stop failures](brake69.md) still apply.

The joint’s 11.766 N·m worst feasible three-brake demand explains the **restricted** 12 N·m controlled screen. It cannot justify arbitrary elevators, high-friction stops, a 12 N·m unmodulated spring brake or use at a public site. A modeled 47 ms delay at 60 mm/s on 2% descent plus ideal 0.02 g braking uses 15.25 mm. At 150 mm/s it uses 71.89 mm. A gap is no allowance for stopping distance. [ADA §§407.4.3–4](https://www.access-board.gov/ada/chapter/ch04/#40744-leveling) treat gap and leveling separately. Simultaneous extrema are a stress case only. Check each actual floor, direction, profile and recovery plan.

Only the Lean 80 barrel clears the comparator, with 1.0 mm radial and 1.4 mm axial room. The four larger barrels exceed both dimensions. This excludes electrical exits, keys, passive capture and release travel. Require an actual hub retained after input separation, a qualified output restraint with switch-off energy and hot response data, and a controlled stop independent of motive power. Establish this at a single corner before extrapolating four. No release.
