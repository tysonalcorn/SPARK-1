# EE36 | 48 V survey and wheel interface

**Keep the single fixed 1,920 Wh N40 in the S36 design study. Keep two removable Grin packs as an attended fallback.** Neither has a qualified installation. The fixed architecture eliminates a staffed stop over the modeled route. Its extra 6.1 kg on board buys only 71 Wh of margin under a reduced-load target. Certification evidence for the N40 is missing. Require the exact certificate and use conditions before advancing that pack, or a certified substitute with a fresh fit and load check.

Digital comparison only. EE35 stays frozen. Power, charge, pack handling, movement, fabrication and site operations are held. No repository changes, procurement or supplier contact are authorized by these files.

## Decision at the full route

The delayed benchmark includes three floors, 24 rooms, six revisits, 60 door passages, three elevator rides including return, one extra 30-minute pause, staged return and locally powered export. The model withholds 25% for usable capacity, temperature and aging uncertainty, then protects 20% of the remaining energy for dispatch reserve. Only 60% of nameplate energy is scheduled. Battery figures below exclude the carrier. The partial price includes the indicated pack count and one charger at reference prices in USD. No set is verified charge-compatible.

| Candidate | Installed / spare | Battery kg carried | Dispatch per start | Limiting leg | Margin | Catalog comparison |
|---|---|---:|---:|---:|---:|---:|
| Aegis ABL-048040P fixed | 1 / 0 | 11.1 | 1,152 Wh | 1,080.78 Wh | +71.22 Wh | $929.98 |
| Grin B4821LiM-DT, one | 1 / 0 | 5.0 | 610.56 Wh | 1,073.93 Wh | −463.37 Wh | from $712.50 |
| Grin, swap after 13 rooms | 1 / 1 | 5.0 | 610.56 Wh | 588.24 Wh | +22.32 Wh | from $1,312.50 |
| Aegis ABL-048020P, same swap | 1 / 1 | 5.3 | 576 Wh | 588.41 Wh | −12.41 Wh | $866.97 with historical charger reference |
| Epoch GC2-R-B4830 fixed | 1 / 0 | 15.5 | 921.6 Wh | 1,074.85 Wh | −153.25 Wh | $1,058.00 |

Reference battery conditions are 42 V open circuit for NMC or 48 V for Epoch and 0.35 Ω combined at a deliberately adverse point. The constant-voltage calculation has no cell discharge curves. Remaining capacity above the voltage shutdown point must be established physically. Freight, tax, installation, termination, interlocks, arrest, controller and shop work are excluded. [Delta](delta.csv) is outside the order register. Wheel, controller and harness references point to G37-25/27/30 once. No extra E-MOTOR, E-X1, E-X2 or prior 24 V allocation. Use one carrier and one battery architecture.

**What changes the decision**

- [Regular and delayed cases](mission.csv) take 331.46 and 401.38 min respectively on the fixed route at the reduced-load target. Regular uses 941.78 Wh. A 13/11 attended split takes 434.38 min in the delayed case, including one assumed ten-minute service and a second safe-stage return, shutdown, boot and localization. Five cold starts are unnecessary in this target model.
- [A mere 10 W increase](sensitivity.csv) throughout the delayed mission consumes the entire fixed-pack margin. With 99 isolated transitions at 30 s and 220 W each, 1,228.42 Wh is required, **76.42 Wh over dispatch**. The high-duty envelope uses 2,194.44 Wh. The source-current screen may pass even when energy fails.
- [G37 wheel test target](overturn.csv) is 70% on the driven axle with absolute lateral center-of-gravity offset at most 50 mm. At 110 kg, all roll moment on that axle, 6.35 mm edge and 1.5× torque factor, the heavy wheel needs 27.68 N·m or 6.54 A RMS in the model. Light-wheel grip would need μ 0.760 at the edge. The minimum single-wheel stopping force surplus across 80–110 kg is 5.37 N before dynamics. All four fail at 80 mm offset. Independent yaw restraint, arrest and thermal limits remain open.
- [S36 fit](interface.csv) supports a raised controller envelope and transverse connector gauges. The routed leads conflict with those housings. A wiring revision and positive mechanical support are necessary before bench design. [Grin](fit.md) fits only as a replacement study with the revised hood and new rail. A 4 mm perimeter allowance fails the closed hood.

[S36 cross-check](bridge.csv) uses 1,080.99 Wh with the same 110 kg sill challenge and the revised L12 sensor allocation. The additional 0.22 Wh leaves the decision unchanged.

See [mission and electrical assumptions](power.md), [pack sources, assembly and holds](fit.md) and [replay instructions](verify.md). No safety, endurance, autonomy or assembly validation is implied.
