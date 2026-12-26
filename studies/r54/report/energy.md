# R54 · EE51 independent energy and protection review

**Keep both layouts on hold.** A three-hour trial depends on its precise duty sequence. Avoid using elapsed time as a dispatch rule. Both isolated packs must retain enough energy and terminal voltage to complete the leg and stop safely.

Run `python3 -B energy.py` from the report directory with the frozen EE51 folder beside it. [Results](energy.txt) cover 364 component-to-leg energy reconciliations, 84 ordered single-leg integrations, 138 service calendars and 720 protection rows. This is independent arithmetic on frozen loads and design assumptions. No supplier approval or bench testing is implied.

## Mission decisions

* Dispatch allowance per 30 Ah pack is 15.60 Ah at 65% accessible capacity and 20% reserve. In upper / propulsion order, shared stress service draws 13.37 / 13.97 Ah for the designated three-hour route and 18.21 / 19.16 Ah for four. At one-second integration the **first three hours of the four-hour trace already use 14.89 / 16.19 Ah**. Propulsion passes reserve at 175.73 minutes. Cold three-hour end bursts reach only 39.64 / 39.34 V.
* Even the optimistic trim case leaves room for just 2.13 W additional continuous propulsion load over four hours in service. Cold drive use is 16.09 Ah. Credit depends on effective mechanical stow, reduced yaw demand and low brake and standby losses.
* The shared uninterrupted survey demands 1,983 / 1,753 Wh over the planned route. At one-second resolution reserve is crossed at 141.1 minutes and computation stops at 210.4 minutes. Draw at cutoff excludes unfinished work. A simple 45 V, 52% dispatch comparison needs 84.7 / 74.9 Ah, roughly 31.9 kg of bare batteries at unchanged specific capacity, before mass feedback.
* The lean three-leg service study with two pack pairs and one charger per domain takes 658–768 minutes including two attended stops. Cold versions fail the burst screen. **54 of 138 calendar entries contain at least one failed depth-voltage test.** Filter each leg before using any turnaround time. The model assumes simultaneous authorized charger access, effective charging rates and taper. It does not establish temperature readiness, recovery after faults or autonomous continuation.

## Protection and evidence

At 40 V entering the shared breakers, the hot simultaneous upper and offset propulsion loads require 792.15 / 658.62 W, draw 19.87 / 16.51 A and leave 39.876 / 39.897 V downstream. Upper headroom to nominal 20 A is 5.35 W. At 1.25 times consumed charge the cold curve limits dispatch for those loads to about **13.27 / 13.58 Ah** even with only a 40 V downstream requirement. These are sensitivity limits using 6.25 mΩ, without additional harness drop or derating. A supplemental breaker cannot guarantee a current ceiling.

The frozen EE51 source ledger identifies a BOOANT 13S pack with a 40 A controller application limit. Its sample discharge to 37 V after 8 A charging differs from the proposed 39 V minimum and 5 A charger. Obtain variant-specific loaded voltage and recharge curves. The RSD-500C-24 nameplate caps 26 V operation at 17.72 A before thermal derating. One split axle at 230 W exceeds the TEP's nominal 216 W by 14 W. Even 930 µF on the yaw output absorbs just 0.68 ms of 196.8 W between 50 and 52.8 V. This illustrative energy bound supplies no regenerative protection. Require proven branch selectivity, controlled startup and restart, independent arrest, reverse-energy containment, cooling and measured simultaneous end-of-leg loads before selecting hardware.
