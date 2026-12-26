# S44, EE44 and G43 handoff

## Interface for systems

Use the [1,964-body comparison](joint.zip). It combines L22 with the actual S44 receiver, arm and tray changes, and R47 cowl. All [65 revised part IDs, bounds and volumes](coordination.csv) agree with the S44 decorated table to 0.00005 mm³ and 0.000005 mm. This is a geometry reconciliation. It does not certify common safety, retention, articulation or steering.

Use the complete 710-row [mass centroid ledger](centres.csv). Remove S44's entire L21 module including six shared post screws and its 63 g lead allowance, then insert L22 with screws **once**. Weight the catalog reservations at their geometric centers, pending real mass properties. L22 upper modeled mass 4.751543942 kg, center X14.0403, Y−2.6293, Z972.7218. Mass moment about Z300 is 3.19647 kg·m. Relative to 7.23254 kg at Z943.68, the high-mass change removes 1.45894 kg·m before remaining hardware. Keep reserves for the rotary feed, bearing fits, protection, encoder, drive leads, actual fasteners, cooling and independent retention. No claimed 3.5 kg net cut.

## Actual battery keep-out

[EE43 upright case and connector](ee43-narrow.step) and [bay checks](bay.csv) use actual project reserve shapes. Remove the older battery and carriage owner groups for this comparison. Do not conflate it with the closed S44 reference.

* Upright package intersects 55 retained bodies and four lead gauges. Its plug (X ±57, Y ±26, Z800–828) intersects 3,491.315 mm³ of drive shaft and 23,392.205 mm³ of slip unit.
* Moving the plug alone to Y+48 moves its bounds to Y22–74. It clears a 4 mm isotropic expansion and strikes at 5 mm. Y−53 and Y−70 hit the fork. No source supports moving the battery receptacle. Treat this as a keep-out for a future remote service interface. It does not validate the pack.
* The flat 310 × 185 × 160 guard reserve at Z460 hits 66 bodies. Rotating the actual 185 × 160 × 310 envelope around Y gives a different orientation with 58 hits. Rotation −90° leaves the port clear through negative-X travel alone. Rotation +90° hits seven parts at rest. **All complete pack alternatives fail this reference geometry.**

## Dwell torque and energy

The [EE44 24-room data](ee44-yaw.csv), scan_and_interaction, CPU split, index 1, assumes 5,892 s of active yaw, a 2 W idle allocation and 6.134 Arms in active phases. At zero electrical holding current the earlier model gives +45.96 Wh. At 1 A +37.48 Wh, at 2 A +12.02 Wh, at 3 A −30.46 Wh, and at 6.134 A −274.63 Wh. Its stationary energy intersection is 2.327 A or 0.626 N·m. These are modeled sensitivities with legacy vehicle mass, not updated traction predictions, settings or permissions. Without OEM processor power the parent study reports −54.74 Wh. The adverse concurrent case falls below the 40 V threshold. Do not trade away braking, sensing or privacy to close the difference.

The 610 new CAD mass rows that rotate before charging motor and bearing internals total 2.562935 kg, with X26.18, Y−4.04, Z1021.53. Their eccentric mass moment is 0.06788 kg·m. [Inclination and acceleration screen](balance-yaw.csv) uses the worst azimuth torque m·e·(g sin θ + a) plus an imposed cable/friction bias. A level, stationary vertical spindle has zero gravitational yaw torque. Neither the actual grade nor bias, cogging, cable seal drag, antenna action or motion transient is qualified.

| 10° incline, 0.5 m/s² lateral and 0.15 N·m bias | Torque | Current at hot Kt | DC hold estimate at EE44 index 1 |
|---|---:|---:|---:|
| L22 current eccentric moment | 0.300 N·m | 1.11 Arms | 1.45 W |
| Adverse 3.8 kg at 70.7 mm | 0.742 N·m | 2.76 Arms | 8.91 W |
| Conditional 3.8 kg at 10 mm | 0.234 N·m | 0.87 Arms | 0.88 W |

Balance by distributing hardware near the spindle where possible. A single mass countering the current eccentric moment at R130 would weigh 522 g and would alone exceed the 254 g residual target. For a 3.8 kg assembly, the modeled extra permitted eccentricity under this load case at 0.626 N·m is limited to **56.9 mm total**. The 10 mm objective is a sensitivity. No hidden counterweight or new placement is assumed.

## Spring brake screen

[Mayr ROBA-servostop Cobot, Type 8981.29001, p. 8](https://mayr.com.sg/wp-content/uploads/2025/03/p.898000.v05.en_08_11_2022.pdf#page=8), [manufacturer configuration](https://new.mayr.com/en/service/product-configurator/safety-brakes/roba-servostop-cobot~40645). A spring-applied brake could engage at standstill without coil power, release before yaw, and avoid a cable wrap. The manufacturer specifies nominal braking torques subject to interface, temperature, wear and application effects. No load-holding guarantee or independent fall-arrest rating is assumed. [Five sizes](brake.csv) were screened against the actual Ø46.88 spool, Ø94.16 housing bore and 23.01 mm axial space between motor and shoulder.

* Size 60 nominal 1.4 N·m misses even 1.65 N·m. Sizes 70 and 80 nominal 2.7 and 4 N·m have Ø29 and Ø33 driver holes. Both obstruct the Ø34 central feed, before the spool wall. Size 90 nominal 6 N·m has Ø40 driver and Ø98 exterior. The radial shortfalls are 3.44 and 1.92 mm. Size 100 Ø47 driver and Ø108 exterior exceeds housing radius by 6.92 mm. It weighs 810 g and still delivers only 9 N·m nominal.
* At 100 °C, the supplier reduces the nominal figures by 20%, at 120 °C by 30%. Check maximum torque tolerance +75% against mount reactions. None provides a credited arrest for 16.77–24.27 N·m. No brake was placed, priced or charged to the head.
* The 24 V release and 8 V reduced holding voltages refer to the **released coil**, separate from spindle holding torque. Size 90 has 71.6 W pull-in, 8 W released. At 120 imposed 0.25 s pull-ins and the EE44 yaw duration this would consume 13.62 Wh coil, about 17.03 Wh at 80% feed efficiency. Pull-in timing is a sensitivity, not a drive specification. The notional +28.94 Wh remaining omits added weight, peak concurrency, accessory power, brake proving and conversion transients. The brake does not fit.

Reject the five direct-fit brake options. Keep independent gaze available as a design objective on the stationary tabletop while the neck is parked. For the chassis, prove real holding losses, balance and independent overspeed and power-off safety on a supported instrumented fixture before enabling continuous rotation. Re-run electrical concurrency and the mission schedule with actual mass, measured duty, guarded interaction and missed-room coverage.
