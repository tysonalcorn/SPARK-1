# Separate reserve budgets

[Power replay](power65.txt) · [EE64 duty](../EE64/hardware/electrical/ee64/tables/duty.csv) · [conditional dispatch](../EE64/hardware/electrical/ee64/tables/dispatch.csv).

**Neither drive has demonstrated the mixed-use or survey target.** The calculation integrates stage seconds and power separately for the upper and traction rails. Each gets 737.34 Wh in the sample sensitivity, from 1,355.4 Wh × 0.8 retained capacity × 0.85 temperature multiplier × 0.8 dispatch fraction. The upper rail cannot lend its unused reserve to traction.

| G62-based study | Three-hour upper / traction Wh | Three-hour trace to first reserve | Full 469.38-minute route upper / traction Wh |
|---|---:|---:|---:|
| K source allocation | 651 / 1,154 | 104.9 min | 1,960 / 3,054 |
| K target | 603 / 858 | 143.6 min | 1,836 / 2,283 |
| HG source | 651 / 831 | 152.3 min | 1,960 / 2,220 |
| HG target | 603 / 799 | 164.6 min | 1,836 / 2,135 |

These are separate EE64 studies with assumed loads. No transfer of the kg, brake duty or efficiency to S60, nor any measured runtime. K uses a proxy input floor. The 111 minutes of modeled motion in 180 minutes already exceed 60% of that interval if all moving periods were at rated load. A winding temperature and load map is required. Even cutting K source brake draw to 5 W continuously in the arithmetic leaves a 246 Wh traction deficit. No brake may be disabled to obtain this credit.

The alternate KEB controller experiment is a replacement. At 12 V hold, three events per minute and 90% conversion, smoothed versus pulsed current gives 718–772 Wh traction in three hours, turning 20 Wh headroom into a 35 Wh deficit. Even smoothed four-hour traction requires 957 Wh. The favorable full route needs 1,809 / 1,934 Wh. Thermal, EMI, release, holding current, mounting and renewed guard qualification are missing. The dispatch table does not use this brake alternative.

Cold 30-second, 20% state-of-charge stress assumptions give 44.759 V open circuit and 361.86 mΩ total resistance. At a 41.5 V guard and 19 A cap that permits just **374 W**. The target K restart requires 518 W and total resistance at most 261 mΩ. The 836 W sill needs at least 43.99 V at 19 A, limiting total resistance to roughly 40.5 mΩ at this open-circuit voltage. The modeled battery alone exceeds that. A larger Ah label alone cannot fix undervoltage. The loaded 41.5 V guard and 19 A cap are study assumptions. This is a combined resistance and delivery constraint, not a measured pack rating.

I checked 135 energy cases and the clock, both rail allocations, reserve and charger reuse of 159 schedules. In the K target sample, 5% extra allocation and 6/5/5/5/3 rooms give **715 minutes with five ready pairs**, **1,574 minutes with two pairs**, **2,455 with one**. This assumes 25-minute attended exchange, 420-minute charger occupancy per reused pair, 15-minute stand-down, two independent chargers and one actual extra 30-minute hold. Five $1,299.98 price-reference pairs would add $5,199.92 to the one already counted, before carriers or protection. No evidence supports that service process. The K source sample stops at 23 rooms in the original grouping. Splitting approved export into a fresh, isolated last session is arithmetically possible in one conservative 11-session example, about 1,064 minutes. It is a counterexample to a grouping limitation, not a practical solution.

Retain the full authorized multi-floor target. Record each route's measured door width, approach, swing, actuation force, release and latch, signed sill and gap in both directions, grade, normal button reach, people clearance and retreat. Keep unknowns and inaccessible rooms explicit. Limit capture to authorized floors and rooms, check coverage, preserve physical stop authority and approve export separately. No access bypass, emergency controls, obstruction, hot swap or unsupervised charging. Neither staffed exchanges nor an interrupted leg prove autonomous completion.
