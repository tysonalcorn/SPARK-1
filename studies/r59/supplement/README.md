# R58 supplement • EE56 power and service limits

Independent digital sensitivity. Separate from the sealed R58C candidate. No hardware selection, fabrication, charging, swapping, motion or power approval. Keep the four powered corners and packs low as a packaging target. No demonstrated loss-of-support arrest, mount retention or independent braking.

## Evidence and replay

Run `python3 -B ind56.py SPARK-1-EE56-review.zip` with the frozen EE56 archive, SHA-256 `4da166c2d1ed10be82b3769569d11731f16f40170308abd91c9364602f5a12a1`. Compare stdout with ind56.txt. Read-only CSV analysis with 63 archive members, 38 tables and 22,466 data rows. No private replay context, CAD, manuals or other supplier assets are redistributed. The separate R58C comparison covers S53, G55, EE55 and L33 including their alternative mass ledgers.

The independent integrator uses EE56 phase times and battery-side powers, a piecewise discharge curve, 75% capacity scaling, a 2.2 V cold offset, 86.25 mΩ effective resistance and intervals of at most five seconds. Each pack starts full with its own 15.60 Ah mission allocation. The upper peak includes a separate 1.355 A tail. The pulse guard is 40.5 V and 20 A. Reserve times mark the start of the crossing interval. Peaks are conditional demands evaluated at each charge state. This does not simulate cell imbalance, protection transients, actual brake timing or conversion dynamics. Calculations after a limit crossing show demand only.

## What changes the decision

- Three-hour cold stress gives 13.209 Ah upper and 13.534 Ah drive in the thermal case. The adverse sink case needs 14.145 and 15.732 Ah. Drive guard fails near 171.58 min, before the charge budget near 175.08 min. This model needs at least 4.806 W less battery input at all times including peaks on that rail to clear both limits. Do not count an average saving alone.
- Separate four-hour workload requires 18.075 and 18.642 Ah. A single continuous 469-minute survey reaches the upper reserve near 135.12 min, before the voltage guard at 136.12. No credit for continuing beyond the first failed gate.
- With desk export separate, third field leg in the thermal case ends at 15.58062 Ah and 40.585 V on the upper rail. Only 0.01938 Ah is free above the planned reserve. A continuous additional 0.261 W consumes it. An extra 0.5 W exceeds the budget by 0.01778 Ah despite a 40.563 V pulse guard result. At 150 W total upper load after this leg, 15 more seconds leave 0.00434 Ah and 20 more seconds exceed budget. This is a sensitivity, not a permitted shutdown window. The adverse sink case exceeds both budgets. Three legs with export still on the robot also fail the upper budget in the thermal case.
- EE57 should require a return path, wait, safe isolation and retained-load allowance on **both** rails at every departure and before every transition. Include restart and loss of charger availability. Stop the model at the first limit. Attended cold exchanges or desk export are separate operating concepts. No autonomous completion or hot swapping is shown.

## One mass and cost delta

Four controller substitutions at 80 g versus 300 g save 880 g. The 800 g finned converter replaces 287 g, adding 513 g. Deduct 367 g once. The G55 and S53 moving-head comparisons become 110.139 and 110.432 kg. Applying R58's common skin or catalog bearing sensitivity respectively gives 110.144 and 110.440 kg. With another 2.129 kg of trial growth and a 110 kg comparison ceiling, four complete drives must average no more than 4.432 or 4.358 kg respectively, versus 5 kg assumed. Weigh real brakes, hubs, wiring, mounts and cooling. No support-loss benefit is inferred.

Nine EE56 study extensions give USD 2,613.73, a USD 173.18 increment over the EE55 electrical subset. Keep 52 open or bundled rows unresolved. If retaining S53's separate USD 77.80 bearings, the same partial reference is USD 2,691.53 plus GBP 2.28 separately. Do not add the full S53 subtotal to EE56. Neither number is an order total.

## Hardware checks that remain open

The [Technosoft iPOS8015 XZ manual](https://technosoftmotion.com/wp-content/uploads/P091.022.iPOS8015.XZ_.UM_.0825.pdf#page=38) sections 3.16.3–3.16.8 give approximately 80 g, XZ-CAN envelope 93 × 43.8 × 30.4 mm and installation conditions. From EE56 station boxes the closest paired gaps are 82.2 and 8.2 mm against 4 mm horizontal spacing. This does not check 5 mm wall, 10 mm removal and 15 mm overhead space, late tools, cable bends or heat sinks. The no-sink 8.5 Arms condition and baseplate temperature limit must be reconciled with actual winding, load, brake and mounting. Do not assume 15 Arms continuous in the pod.

The [TRACO TEQ 200WIR datasheet](https://www.tracopower.com/sites/default/files/products/datasheets/teq200wir_datasheet.pdf#page=3) pp. 3–4 lists typical thermal resistance and shutdown. At 45 °C ambient the adverse continuous peak loss gives 89.17 °C with 1.45 K/W and 100.21 °C with 25% higher resistance. The 105 °C minimum automatic shutdown point is **not** an allowable design case temperature. Check actual derating and 20 LFM conditions in the closed bay. Verify independent inhibit, overvoltage protection and safe restart since open remote control enables output and thermal recovery can be automatic.

The sleeve, support and converter comparisons remain provisional. This supplement checks station bounds and electrical evidence, without repeating the team's complete CAD sweeps. No new real wheel mass, winding, thermal, service, arrest or endurance measurement was supplied.
