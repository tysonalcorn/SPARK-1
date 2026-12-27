<!-- SPDX-License-Identifier: MIT -->
# R68 · Service support and keeper limits

**Keep cassette removal on hold.** The rear fault summary counts 172 projections outside the contact region. Another 332 positions have no qualifying support at all. Losing zones 0–7 therefore fails **504 of 504** positions at 0.2g. A separate cradle must retain the load through shared foundation loss.

Run `python3 -B service68.py PATH_TO_EE67_TABLES`. This uses the S host only, with 2,423 bodies. The script recomputes 72 rows of `holding.csv` from `S_transfer0.csv` at 1 mm increments from 0 through 503 mm. For each symmetric zone or whole-track loss, span endpoints and surviving track centerlines define a rectangle. Require 5 mm overlap, ±20 mm CG uncertainty and 93 mm disturbance height. At 0.2g the half-width is 38.6 mm.

* Losing the outer frame leaves 4.4 mm. At 0.2473g the remaining 43 mm track reaches zero lateral margin. At 0.25g all positions fail.
* Losing one transverse zone leaves at least 12.9 mm. Losing both front zones fails 12 positions. Losing the common negative side fails every position.
* Stop faces begin at 503 mm travel, only 3 mm beyond the nominal stroke. At 503.5 mm both stops overlap the pan by 288 mm³ each in `endstop.csv`. No impact capacity follows.

The EE67 keeper model uses two 3 mm wall penetrations, 2.7 mm heads and collars with 3 mm blind ends. Removed volume in `hosts.csv` and individual volumes imply **0.25 mm radial clearance through the pan and only 0.10 mm inside the collar**. These are distinct interfaces. The 154 mm spacing yields 0.672 mm differential axial displacement at 0.25° yaw. The half-lag deduction in `register.csv` is a screening allowance. For yaw about the keeper midpoint, pure transverse center shift there is only 77 × (1 − cos 0.25°) ≈ 0.00073 mm. Establish the actual pivot, angular engagement through the bore lengths, synchronization and lateral tolerance before claiming fit or interference. Require independent engagement detection, axial retention, anti-runback and rated restraint before any release. No physical tests.
