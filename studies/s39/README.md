# SPARK-1 • S39 stationary torso and service study

**Socially Perceptive All-Purpose Robot Kit. Digital fit review only.** The first physical proposal is a small, independently supported panel-and-controller test article. Every physical gate is closed. No cutting, printing, mounting, lifting, purchase, energized test or operation follows from this study.

![Stationary torso sequence, rear left](results/sequence.png)

| Review article | CAD and index | Scope |
|---|---|---|
| Independent stationary torso | [331-body STEP and BREP](results/Fixture39.zip) • [ordered parts](results/parts.csv) | Bench plate, short skids, open extrusion frame, 16 backed seats, two bands of four full-size quarters, dummy controller and its actual fastener geometry. Eight panels only. The rest of the vehicle stays off this stand. |
| Isolated print studies | [Two coupons and eight panels](results/skin.zip) • [orientation and checksums](results/skin.csv) | Geometry only for the Flashforge Creator 5 Pro. Never substitute these for load-bearing parts or use them as a qualified print job. |
| Full parked comparison | [2,343-body BREP](results/parked.zip) • [body order](results/combined.csv) • [42 replacement STEP solids](results/change-set.zip) | Retains the S38b upper assembly, expressive eye and mast, folded arm, tray, sensor bridge, styling, secured N40 and commercial drive reservations at full scale. Model includes size gauges. No usable mobility or handling claim. |
| Review order | [Assembly and hold points](assembly.md) • [interfaces and mission](interfaces.md) • [replay](replay.md) | Trial order, tooling, load demands, conflicts, procurement exclusions and tests required before any release. |

## Decision

Start review with two screw-seat coupons and one loose panel. Review the anchored torso next. Keep the controller blank lightweight, tethered and isolated. The stand omits the battery, motor, caster, tray, arm, moving head, controller electronics, host cable and safety fixture. Its end-tapped posts cannot carry the proposed L16 interface. The separate full vehicle model preserves the 48-inch design direction and all functional objectives.

The controller bracket has two staggered through-taps per front lug instead of the breached central blind bore. The drawing uses a 10 mm M5 head with a 90° seating surface. The quantitative fit depends on actual head form, insertion order and clear wiring. A full-size installed drive controller remains unselected.

![Carrier connections and captive panel section](results/details.png)

## What changed and what it would cost

* [22 stand lots](results/lots.csv) assign all 331 records once. Each id is a model occurrence. Purchase quantities are loose-unit demands unless an explicit stock blank, pair or pack is specified. None is an order. Separate the [cuts](results/cuts.csv), [five stock blanks](results/stock.csv) and [filament sensitivity](results/filament.csv). Candidate sources and comparisons were checked on 2026-12-25.
* The four priced extrusion and hardware lines plus three supplier cuts total **$177.52**. The five aluminum blanks total **$398.81**. The **$576.33** combined reference covers raw material and selected frame fittings only. No price is assigned to the unconfirmed hardware, dummy, clamping, taps, assembly, finishing, bench foundation, safety catch, freight or taxes. Nominal blanks with little trim stock may need replacement. The smaller square bench plate permits the one-foot-square comparison. No oversized half-inch sheet or repeated backing-plate cost is included.
* One-color mesh volume with a solid PETG proxy and 20% excess suggests two one-kilogram spools or **$43.98** at the [existing reference rate](../../procurement/filament/prices.csv). A 65% excess requires three. Actual slicing, supports, purge and colors control final consumption. Do not add this to a full vehicle feed allowance.
* **8.477 kg** is the stand solid-volume proxy excluding the unknown controller dummy, table, external anchors and catch. This includes 3.067 kg of plate and 1.204 kg of solid-equivalent panels. The [20-2020 catalog](https://8020.net/20-2020.html) gives 0.0247 lb/in, approximately 2.24 kg for the installed 5,072 mm. The family-shape CAD gives 2.32 kg. This difference is a reason to verify the actual extrusion and accessories before a build.
* The vehicle and the stand are alternatives. [Change accounting](results/change-mass.csv) gives **+28.009 g** for controller hardware and **+52.413 g** for the G39 guide, about **+80.422 g** total relative to S38b. The same controller gauge occurs once. The new arrangement leaves real cable, support and restraint mass open. [Replacement register](vehicle-delta.csv) distinguishes the provisional vehicle from the unmodified [canonical bill](../../BOM.csv). No mainline cost or design status changes here.

## Stop before hardware

One-post side loading gives 20.09 mm ideal cantilever deflection even before joint flexibility. The assumed M4 stud stops test-panel sliding but cannot independently retain a rotating panel after another fastener fails. A real support and a separate catch require ratings, anchorage, loss-of-fastener checks and physical evidence. No bench safety credit transfers to the mobile robot.
