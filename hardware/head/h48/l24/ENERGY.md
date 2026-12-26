# Electrical interface and mission sensitivity

Use the [EE46-matched ledger](inputs-ledger.csv), [phase source](inputs-phase.csv), [L24 results](energy.csv) and [calculation](budget.py). The two 624 Wh dispatch figures are independent. EE46 H20 assumes 1,040 Wh nameplate × 0.80 × 0.75. A traction source of equal usable capacity is hypothetical. Do not pool the islands, subtract the same reserve twice, or infer that the physical battery trays fit.

## Same future load cases

| Use | EE46 warm upper | Spring PWM warm upper | EE46 stress upper | Spring PWM stress upper | Separate warm / stress drive |
|---|---:|---:|---:|---:|---:|
| Original 3 hours mixed | 390.87 | 371.60 | 597.81 | 558.70 | 201.04 / 347.42 |
| Original 4 hours mixed | 518.56 | 492.89 | 794.68 | 742.58 | 268.76 / 464.80 |
| Uninterrupted 469.38 minutes | 1,264.62 | 1,214.37 | 1,879.08 | 1,774.68 | 545.66 / 937.63 |

All entries are modeled Wh. Mixed use assigns no rooms or elevators. The survey allocates 24 rooms, six revisits, three elevator events, 111 restarts and 5,892 seconds of yaw. Four hours stressed misses the upper allocation by 118.58 Wh even with load substitution. The 469-minute upper fails outright. The 1,152 Wh N40 comparison still misses by 62.37 Wh warm even assuming a compatible mount. No coverage, traction, elevator, autonomous recovery or mapped-room success has been demonstrated.

## Spring-hold comparison only

Use the SL09 normally closed for parking, 14 W while released or evaluate the [Kendrion 34 70125C02 controller](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes/Datasheet-electronic-modules-rectifiers-Slim-Collection-34-x0125C0x-PWM-2023.11.pdf) at room temperature. The latter is a 24 V boost followed by 12 V holding voltage, about 3.5 W ideal resistive coil power. **This holding voltage keeps the brake released while moving.** The coil and yaw motor are assigned zero stationary power, with the existing two controller watts retained. Mechanical engagement, dropout and release timing need independent monitoring. Never drop head support or remove all active restraint on the strength of this assumption. The study excludes motion release.

The current model replaces panel input at each stage using the same arm power and converter curve, with 80% efficiency for the brake feed. Boost sensitivity allows one release per 10 seconds of yaw plus one per leg, 0.22 s per event, 10% extra path loss. It is a comparison, not an observed duty cycle. Verify controller thermal derating and safe release voltage, inductive suppression, magnetic isolation, residual drag, controller idle draw, stored energy, power loss while turning and blocked release under prevailing load. If the PWM module fails qualification, full-voltage release raises warm mixed 4 h to 503.50 Wh and survey to 1,236.09 Wh. A lower torque alternative in the table assumes a balanced 0.5 s ramp and omits unmeasured shock losses. Do not select it for budgeting.

The [hot spot sensitivity](heat.csv) places copper plus coil losses into a hypothetical 340 J/K node at 40 °C ambient. At 1.65 N·m the warm current reaches 6.134 A and copper losses 38.36 W. The adverse values are 6.815 A and 63.69 W. For 3.5 W released coil power the steady thermal paths to stay below 85 °C would need at most 1.075 and 0.670 K/W. A 1.3 K/W trial reaches 94.4 and 127.3 °C during a contiguous 5,892 s challenge. Verify actual winding, driver, shell, brake, camera and cable temperatures at worst duty. No ambient rating uplift has been used.

[Coincidence stress](peaks.csv) gives 39.95 V during 180 W arm, 160 W other load and 14 W coil, 42 V open circuit, 0.15 Ω and 0.2 V fixed loss. EE46 separately reports 39.27 V stress under its simultaneous case before this revision, below 40 V. Do not relax its independent inhibit, overcurrent, low-voltage, thermal or isolation gates. Individual converters, channels, fuses and wiring need verified recovery, cutoff and unpowered-safe behavior.

## Staged continuity

At 624 Wh per island, the tested two-leg warm schedule still draws up to 695.41 Wh upper. Three attended legs reduce the largest warm upper to 498.17 Wh and separate drive to 216.05 Wh. Stress three requires up to 728.99 Wh upper. Six attended legs give 477.31 Wh upper and 225.67 Wh drive at most. With precharged sources and the EE46 allocations of 30 minutes repeat/relocalization plus 20 minutes exchange per change, these take 569.38 and 719.38 minutes. The delayed upper sensitivities of 520.86 Wh warm three and 523.69 Wh stress six fall below the reduced 540.8 Wh line only with the assumed coil and stationary reductions. Original EE46 cases still miss by 8.82 and 29.56 Wh. These counts are schedule legs, not a procurement quantity or autonomous swapping capability.

Require a level attended service area with independent anti-roll protection away from doors, elevator thresholds and egress. Safe stop, supported manipulator and neck, closed camera shutter, verified capture checkpoint and owner authorization precede isolation. No energized exchange. Both independent rails require validated disconnect, discharge, mechanical capture, polarity protection, rated connectors and precharge. EE46 lower tray clashes and supply interlocks remain open. If position, authorization, brake confirmation, coverage or energy reserve cannot be independently restored, end the route and report missed rooms. No unattended roll, access bypass or automatic continuation across an uncertain floor transition.
