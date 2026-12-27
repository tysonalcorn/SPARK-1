<!-- SPDX-License-Identifier: MIT -->
# G65 T4 fault review

**Hold travel.** Replay `python3 -B grip67.py RESULTS` with G65 `corner.csv`, `mass.csv` and `compliance.csv`. The reconstruction uses G65 build and stop conventions. It solves unilateral contact by eliminating heave, then bounds individual brake forces at zero yaw. Each set of 24 is three stowed mass cases, two offsets, both directions on a 2% grade and two right-side grips. Wheel rates 180/360 N/mm, 4 mm backup gap, 5/1.9 N·m brakes and the 1.5 allocation factor are assumptions. There are no physical results.

| Right-front fault | Grade hold | 0.02 g | 0.05 g |
|---|---:|---:|---:|
| Wheel detached, independent modulation | 24 | 24 | 22 |
| Same, also requiring positive outer cheek clearance | 8 | 8 | 6 |
| Wheel detached, backup brake open, force only | 24 | 24 | 0 |
| Brake open, primary tire retained, force only | 24 | 24 | 0 |

* **Contact limits the credited brake.** The backup stays airborne with a retained primary tire in this set. When the primary detaches, all six forward 0.05 g poses predict 390–732 N backup reaction but put the solid cheek corner at (100, −242.7, 5.5) mm below the floor by 0.197–1.556 mm. Those poses require a new contact solution. A positive residual checks only this cheek, with no shock, tire profile or tolerance allowance.
* **A locked brake behaves differently.** With the primary absent, imposing the backup's full grip-limited drag while moving defeats all 24 slower stops. The right side alone needs an effective fixed drag torque between 1.203 and 1.239 N·m to span both moving demands under this allocation rule. That necessary interval cannot solve the whole vehicle. In the unbiased vault forward 0.05 g case, the rear left unloads. Even placing all right braking at the inboard backup leaves the sole left wheel needing ≥5.144 N·m against 5. A static hold can develop less than full brake torque.
* **Decision.** Restore independent braking at an already loaded patch and preserve an opposing loaded contact after separation. Verify load transfer and usable brake modulation together with loaded ground clearance and passive power-loss response. Do not credit the elevated follower as an independent stop or infer a stopping distance.
