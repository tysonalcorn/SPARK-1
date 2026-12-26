# R48 • Energy is separate from reach and safe stopping

**EE45 controls the current comparison.** No guaranteed OEM accessory watts. A protected 1,920 Wh upper source at 75% usability and 20% further dispatch reserve allows 1,152 Wh. No battery, BMS threshold, charger or common power bus is approved. See [reproduced electrical cases](ee45/notes.md).

## Two different goals

**3–4 hours mixed active.** For four hours the upper load must average at most 288 W after all supply losses, or 249.6 W if only 65% usable. At the 24-room mean rates, the modeled 3/4-hour energies range from 466/622 Wh warm through 721/961 Wh stressed. Averages alone miss the ordering of stops, peaks and duty. A stronger bounded proxy is one EE45 eight-room outing including two revisits, starts, waiting, retreat and export. It takes 235.46 minutes and uses 552.80–858.99 Wh. Upper energy fits even at 65% usability. A 960 Wh drive unit has only 576 Wh dispatch energy at 75% usability, permitting 146.78 W mean for the outing, or 144 W for four hours. Actual traction, electronics and braking demand remain unknown.

**Full 24 rooms, three floors.** The entire 469.38 minute schedule instead needs 1,215.92 Wh warm with estimated balance, 1,264.62 Wh adverse balance and 1,879.08 Wh stressed. Shortfalls are 63.92, 112.62 and 727.08 Wh. Break-even nominal upper capacities at 60% dispatch are 2,027, 2,108 and 3,132 Wh rounded upward. Those larger units have no established fit. Even removing all stationary yaw torque saves only 9.48 Wh from the first case. The modeled warm moving torque would have to average a loss-equivalent 0.662 N m or less at 5 rpm with the assumed holding burden. A 960 Wh traction source would allow 73.63 W average for uninterrupted travel and stationary periods combined. The Hermes traction study cannot supply energy credit to the custom base.

## Continuation comparison

All 32 outings were independently integrated from the detailed phase ledger. Each outing restarts the fixed work. Authorized scope, normal access, operator stop, local capture consent, inaccessible-room reporting and separate export approval remain unchanged.

| Schedule | Minutes before service time | Stressed upper Wh each | Upper margin at 75% / 65% usable | Mean drive W if one 960 Wh unit spans all legs |
|---|---:|---:|---:|---:|
| One 24-room outing | 469.38 | 1879.08 | −727.08 / −880.68 | 73.63 |
| Two 12-room outings | 587.88 | 1114.01 | +37.99 / −115.61 | 58.79 |
| Three 8-room outings | 706.38 | 858.99 | +293.01 / +139.41 | 48.93 |

Two outings at high demand need at least 72.53% usable upper capacity and leave just 7.75 W average growth. Three shorter outings offer a more credible energy margin at the cost of time and two planned interruptions. If recharging between legs, the ideal full replenishment of one high-duty 12-room leg at 546 W takes at least 2.04 h, or 1.57 h for one eight-room leg. Constant maximum power is optimistic. Add taper, thermal and operator time. Each energy island needs a feasible replenishment plan. Cold exchange requires complete isolation, no stored mechanical hazard, support and captive terminals, positive latch verification, restored consent and deliberate restart. A safe end-of-leg location and coverage reconciliation are future requirements. No hot swapping, charger selection or energized exchange.

## Electrical exclusions

At the stressed 240 W arm corner the system falls to 39.419 V versus its 40 V design floor. The modeled concurrent arm ceiling is only 120.55 W before margin. The 118 W schedule is provisional. Two 80 mm joints simultaneously delivering 30 N m at 2,000 motor rpm through 101:1 need 124.42 W mechanical even before losses. Confirm real speed, reaction, thermal duty, inrush, regen absorption and independent undervoltage arrest.

The older [EE44 comparison](power/notes.md) yielded +45.96 Wh only with processor offload and zero holding current. At L22 modeled holding it becomes +35.45 Wh nominal, −1.72 Wh adverse or −31.26 Wh hottest. A −54.74 Wh zero-hold deficit applies without offload. These are separate from EE45. The Aegis metric and inch tolerance intervals disagree by at least 2.84 mm. Resolve actual pack revision, lead exit, charger model, charge polarity, permissible compression and protection before any hardware decision.
