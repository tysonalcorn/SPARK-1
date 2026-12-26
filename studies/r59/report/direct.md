# L35 update · direct yaw still fails arrest and pickup

**Keep F34 on an independently supported stationary fixture only.** Preserve continuous rotation, independent gaze, the 56-LED eye, shuttered camera, mast and exterior in the requirements. The direct spindle principle avoids relying on the earlier friction pair to limit a fault. Its output brake still needs actual mounting and an independent catch. Nothing here qualifies operation.

I verified all four S54 and seven EE57 upstream identities in L35 against the exact archives. See [S54 inputs](../L35/s54_match.csv) and [EE57 inputs](../L35/ee_match.csv). The numerical replay uses the S54 reference, 500 g article and four 5 kg reservations. These masses include one provisional 280 g rotary link on either rotating option and do not include unknown arrest, thermal and electrical changes.

| Option | Head kg | Loaded S54 kg | If 367 g saving unavailable |
|---|---:|---:|---:|
| F34 fixed | 3.683 | 107.824 | 108.191 |
| L35 direct | 6.971 | 111.112 | 111.479 |
| L35 trimmed | 8.016 | 112.157 | 112.524 |

Moving the modeled center from 19.565 to 0.198 mm costs 1.045 kg with the steel trim package. First move existing mass if the optics, cable routes, shoulder sweep and service space permit. Reweigh and check the full gaze envelope after a service replacement. A good static balance is insufficient.

## Independent stop constraint

I recalculated the adverse first moment from 25 gaze positions per candidate at 50% rotating bearing share. The build case adds 50 g at 120 mm, 0.5 mm axis error and 1.1152 kg·mm mast allowance. The challenge adds 250 g at 170 mm and 1 mm axis error instead, retaining the mast allowance. Both impose a simultaneous 4.5 g per horizontal axis shock model and assume constant adverse drive torque. The [RI100](https://www.cubemars.com/product/ri100-kv105-frameless-inrunner-torque-motor.html) peak of 4.95 N·m is a challenge value. No physical bound on fault torque has been established.

At 0.5 rpm, 10° allowed, inertia J, total adverse torque A and delay t, a brake must dissipate ½Jω² + Aθ over at most θ − ωt − At²/(2J). No ramp or backlash. The [Mayr front 90 comparison](https://mayr.com.sg/wp-content/uploads/2025/03/p_898000_v06_en_05_10_2023.pdf#page=8) and [instructions](https://mayr.com.sg/wp-content/uploads/2025/03/b.8981_Cobot.en_.pdf#page=18) inform L35's 6 N·m and 30 ms comparison. A mean response and nominal torque cannot guarantee this step.

* Trimmed build with 4.95 N·m assist from the motor needs 8.510 N·m at 30 ms, or 8.440 crediting point-mass inertia. The **latest ideal 6 N·m step is 12.94 ms**, sooner than the cited roughly 20 ms onset. At 30 ms the maximum motor contribution is only 3.73 N·m under the no-added-inertia assumption.
* In the trimmed challenge even delivering 6 N·m instantly cannot overcome the combined 4.95 and 3.08 N·m. An assumed 2.2 N·m motor limit still requires 7.79 N·m at 30 ms. To stay inside 6 N·m with that delay and challenge, the motor term must be at most **1.31 N·m**. This is a model breakpoint, not a setting. Independent torque containment, actual shock duration, guard travel, bearing separation and measured braking curves govern.
* All 49 early tool axes clear in the source table. After closure 21 of 23 fail. These counts address bit gauges only. Do not remove the crown or load the shaft without a separately reviewed capture and support sequence.

## Power and mission

With L35's 80 °C, 1.65 N·m winding case I obtain 41.14 W running and 124.28 W overlapping pickup. A 140 ms overlap alone consumes 13.90 J above the 25 W allocation. More importantly the weak-source calculation yields 40.114 V running, 39.963 V pickup and 39.893 V overlapping, below the 40.5 V planning guard. Even F34 at the same arm load is 40.222 V. At 100 °C and 0.5 N·m the comparison gives 24.85 W running, but 40.157 V still misses the guard. **Separating the pickup pulse alone does not close the electrical gate.**

[L35 mission rows](../L35/mission35.csv) at 80 °C and 1.65 N·m show 13.15 / 13.53 Ah for the thermal three-hour case, 17.99 / 18.64 Ah over four hours, and loss of peak guard near minute 135 of 469. The electrical replay does not account for rolling loss from the added head mass. The [staffed calendar](mission.md) remains an EE57/L34 comparison only. Any integrated plan must rerun traction, contact retention, cold pulses and route reserves on the same measured assembly.

See [recalculated results](later59.txt). Study-only limits, with no construction, operation or purchase approval.
