# Electrical limits must be applied to the same chassis

[Rail balances](ee64.txt) independently sum 3,168 intervals, recompute the shaft and conversion proxies using the supplied torque, metered floor and upper loads, and check 720 usable-capacity cases. This checks arithmetic. There is no measured motor efficiency map, actual charge taper, cold loop impedance or proven protection chain.

## A real packaging conflict hidden by one-at-a-time checks

EE63 retires 24 G61 envelopes and substitutes 30 prior rail envelopes. Its six component reservations are independent of the S59 installed-wheel study. Repeating the 42 separate seated and perturbed placements against all 2,385 host solids yielded no contact. For independent mount tolerances, each part can occupy its nominal position or any of six signed combinations of matched Y and Z shifts ±2 mm and roll −1°, 0°, +1°. Pairing them makes **six overlaps in 49 cases for each adjacent controller pair**. At opposite shifts and inward tilts the signed separating-axis clearance is −1.244 mm and the intersected reservation is 3,904 mm³ per pair. Contact begins near 0.445° opposed roll with those offsets. The converter pair retains 1.424 mm at worst. This is a reservation-envelope conflict, not a finding about the internal circuit board.

A single rigid transform about Y222.5 Z275 preserves relative spacing. All 42 corresponding placement checks against the host clear as boxes in this alternative. Use a shared alignment datum or prove differential tolerances, then include the actual plate, fasteners, deflection, cooling, seams and wiring service. The common plate itself is absent. Removing the covers alone does not free D00, D10 or CF0. D01, D11 and CF1 respectively block travel. Require supported independent extraction and keyed harness parking for the bank. All eight internal/external BFK and all eight rotor trial positions hit other solids. [Axis sweep](offset64.txt) and [native overlap receipts](plate64.txt).

## Energy and sag

Common EE63 131.417 kg, metered upper mode, 48 V × 30 Ah × 80% health × 85% temperature factor × 80% after reserve = **783.36 Wh per independent rail**. Spare energy is not pooled.

| Example | Upper Wh | Direct RS03 traction Wh | HG100 traction Wh |
|---|---:|---:|---:|
| Three hours | 682.70 | 746.25 | 769.32 |
| Four hours | 908.22 | 995.00 | 1,025.76 |
| 24 rooms, three floors | 2,041.94 | 1,994.28 | 2,060.56 |

* At 44 V open circuit with a 0.20 Ω loop, modeled threshold demand is 778.52 W direct and 829.84 W converted. Solving the loaded source gives 40.119 V / 19.405 A and 39.833 V / 20.833 A. To meet both 40.5 V and 20 A at the same demand, total loop resistance must be ≤182.1 and ≤125.4 mΩ respectively. These boundaries allow no additional transient. The modeled source may not support the cold start even when energy looks adequate.
* With L40 and the 133.190 kg bookkeeping mass, an assumed 4.8 W minimum loss per energized converter narrows the three-hour HG margin to **0.495 Wh** at even sharing and **−1.376 Wh** at 66/34. At 1,098.24 W, two nominal 600 W branches allow at most 54.63% in one branch before thermal derating. These are partitions of a hypothetical stress, not validated current demand. Heavy 139.832 kg misses three hours even before this correction. Including the separate 5.098 kg electrical estimate requires explicit retirement of the earlier 3 kg reserve or a heavier line. With no retirement, 138.287 kg and only 0.60 Wh before the loss floor is an interpolation of the same non-cold duty.
* The K candidate has a separate electrical envelope. At the 44 V / 0.20 Ω corner, 40.5 V limits current to 17.5 A, hence 708.75 W available. Allowing 15 W per corner for logic and brakes and the EE63 controls leaves only 520.39 W against four times 379 W at the rated speed. The rating is not a crawl measurement. Establish actual low-speed continuous and restart curves, current limiting, phase/DC relation, impact ratings, thermal dwell and brake behavior before assigning range. No HG or RS runtime may be transferred to K.
* In the [metered survey dispatch](bus64.txt), the upper rail reaches reserve at 143.07 of 469 minutes. With staff, two pairs of modules, separate 5 A chargers at 65% utilization, 5% leg allowance, 25-minute changes, 15-minute charger clearance and a 30-minute delay, the 8/7/6/3 room segments total **897.10 minutes**. This fallback assumes charge supervision and model capacities. No live swap, unattended charging, automatic continuation or survey completion is demonstrated.

## What would change the decision

Keep the low, removable protected sources. Require measured cutoff and BMS interruption, verified isolation with no regen backfeed, protective hardware interrupt ratings, controlled inrush, fault energy disposal, independent torque shutdown, physically restrained cold disconnect, lockout through fault restoration and safe restart on deliberate consent. Validate the complete thermal and access stack before introducing live sources. The efficient comparison remains a study until the drive supplier's continuous output envelope, wheel braking, loader and chassis fixtures are proved together.

