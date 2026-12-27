# R65 independent L42 review

**Keep the cross-ties for comparison only.** The support relies on actual seating, stiffness and independent retention. Keep continuous yaw as the goal and gaze separate. No motion, assembly, handling, procurement or fabrication approval.

## Configuration and cost

The corrected parked G62, B60 and U60 inventories respectively have 2,448, 2,431 and 2,299 entries. Each lists both cross rails, deck41, the P39 shaft and KM8, and 56 LEDs. Each excludes the original RI drive and Cobot brake. The three 124-subject fit tables report zero hits. These are inventory and table comparisons only.

G62 already carries the L41 support in one mass row. Applying only [the new tie change](../L42/parts42.csv) there yields 128.339 kg. Adding both increments once to S60 core and option yields **117.400 and 132.736 kg**. These are distinct parked chassis, before completing powered yaw. The 8.189 kg parked head comparison now includes the two crossbars, four cross-drilled studs, eight each of nuts, pins and washers, four revised sockets and matched machining. The changes bring support merchandise from USD 449.86 to 300.45 plus the same EUR 3.70 lot. Smaller purchase lots account for USD 214.71 in savings before USD 65.30 in new stock. The planning support total rises from USD 3,474.86 excluding delivery and tax to USD 3,913.71 including the new freight and tax allowances. Even on the same ex-delivery basis, USD 300.45 + 475 + 33 × 90 = 3,745.45, up USD 270.59. The optional powered planning subtotal of USD 5,093.88 plus EUR 3.70 already includes that support. It still has 34 open prices. No complete powered cost follows.

## The joint must stay seated

At 4.8× with one capture contact missing and 50 MN·mm/rad end stiffness, losing the positive-Y web gives 4.548 kN M5 opening with full ties, versus about 10.13 kN without the tie bars in the L42 expanded comparison. The earlier 9.66 kN L41 result tested one sign. In the axial rod model, the same loss gives 7.893 kN, but losing the **negative-Y web gives 8.286 kN**, above the [8.23 kN comparison](https://media.bossard.com/global-en/-/media/bossard-group/website/documents/technical-resources/en/f-004-en.pdf#page=3). Losing that web and tie together raises the result to 10.151 kN with the opposite tie intact. No proof or fatigue credit.

The [length trial](../L42/press42.csv) confirms 498.83 mm² net section. Forcing 0.10 mm excess into rigid ends would require 31.9 kN per bar. Short stock leaves a gap unless the seats move. A single 60° castle index on an assumed 1 mm pitch corresponds to 4.43 kN change per stud for a rigid grip. That indexing increment exceeds the entire assumed 3–4 kN preload window. Neither estimate predicts actual preload. Resolve joint compliance, pin alignment, matched fit, locking and independent support before relying on load sharing. The [G62 tools](../L42/tools42.csv) show 28 clear staged drops. After closure all eight sockets, eight stud draws and two pin approaches are blocked. Pin insertion alone cannot establish access to fold or extract it.

## L42 release alternatives

The isolated nominal 24 ms brake plateau gives 6.74° with a 5 ms motor cut, 7.72° with a 10 ms cut and 11.22° if the fault torque is 4.95 N·m until the latter cutoff. Conditional 4 N·m hot braking misses 10° under the 10 ms single-channel fault. At 4.95 N·m, the motor cut deadline is 7.91 ms at 24 ms brake delay, falling to 0.85 ms at 33 ms. With the 4 N·m hot plateau and 24 ms delay, the zero-drive case itself takes 11.58°. Loss of the only effective brake has no demonstrated independent stop. The provisional 10° limit does not include validated response, backlash, harness strain or actual fault isolation.

The L42 22.15 V coil, 90% supply, 150 mA drive case gives 24.823 W simultaneous with just 0.177 W left. The coil cannot exceed about 22.30 V with all other losses unchanged. At 22.70 V and 88% conversion the case already needs 25.81 W. An actual supply tolerance, low-temperature resistance, driver surge or larger supervision allowance could consume the nominal headroom. No simultaneous motion credit.

## Inherited L41 challenge retained for comparison

An independent angular-impulse screen uses the full paired-bearing challenge, 5.4 rpm, 3.189 N·m assistance and a hypothetical 5.49 N·m step. Cutting a 1.961 N·m jam at 17 ms yields 9.08° at 24 ms brake delay, 13.85° at 33 ms and 19.56° with a 4 N·m hot brake at 24 ms. If drive persists, the provisional 10° target limits sustained torque to **0.813 or 0.092 N·m** at 24 or 33 ms. Even an ideal 0.30 N·m limiter misses the latter.

The [KEB P1](https://www.keb-automation.com/en-uk/products/brakes-clutches/permanent-magnet-brakes-and-clutches/standard-permanent-magnet-brake-combiperm-p1) scenario with 10 W controls at input, 0°C, 22.15 V and 90% conversion draws 24.72 W running and 26.58 W with motor surge. Staying within 25 W during overlap needs at most 20.79 V against a 21.6 V floor. At −20°C and 88% conversion even running allows only 21.17 V. Require proven hardware current limits, loaded voltage and verified torque versus time after isolation and under faults. This is a separate L41 sensitivity, without power or timing credit on either new host.

Run `python3 -B yaw65.py ../L42`. Optional additional arguments are the G62 results and S60 out directories. Compact replay embeds pinned historical values and four space42 extrema. With full inputs it checks source hashes and reselects the extrema. No new CAD solve or physical validation.
