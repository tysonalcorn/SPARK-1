# EE47 · Outboard energy and central drive module

**Latest narrow work** is in [NARROW.md](NARROW.md) and [D-delta.csv](D-delta.csv). Prioritize D for the same-width protected routing experiment. That alternative uses G46 exact and adds a distinct drive-only module string. A–C below are the alternative energy studies on an earlier, separately pinned S46 working snapshot. The mass, shoulder, shell, power layouts and carriers are not interchangeable. Keep the upper H20 inert. D's partial comparison of $1,183.37 includes the reused $971.96 module reference, $203.97 isolated converter and $7.44 in connector elements. Unresolved controls, assembly, housing, charging and safety remain excluded.

**Research only. Keep the wheel offsets. Carry A forward for an inert service mock-up. No powered configuration qualifies.** Two independent, commercially protected 30 Ah packs offer an easier service mass and lower projected width than either taller alternative. A changes where energy is carried and makes the controller tray accessible. Its traction pack cannot supply the four rated drives together. A power-limited wheel system would need fresh low-speed torque, heat, contact-loss and braking evidence before selection. Never infer the required current from rated motor watts alone.

## Vehicle envelope

| Layout | Opposite arm · arm side | Width at rest | On-axis side margin at +5° | Loaded estimate with contactor correction | CG X,Y,Z mm | Partial replacement prices |
|---|---|---:|---:|---:|---|---:|
| A | One flat B30 drive · one flat B30 upper | 690.7 mm | 41.75 mm | 102.48 kg | 7.9, −14.4, 349.3 | $1,503.95 |
| B | Upright RELiON LT drive · one flat B30 upper | 730.7 mm | 1.90 mm | 113.75 kg | 8.4, 15.8, 368.7 | $2,747.41 |
| C | Two stacked B30s, each on its own axle · one flat B30 upper | 690.7 mm | 41.75 mm | 112.37 kg | 7.4, 7.0, 357.2 | $2,153.94 |

Prices cover candidate storage/charge kits and one additional 24 V converter. No prices for the wheel drives, STO controls, contactors, protection, metalwork, shipping, tax or independent fixtures are included. Option-specific charger bundle remains uncertain. Retained upper converters have $471.27 prior references counted outside these replacements. Stop there when comparing against a register that already includes these. H20 remains an inert EE46 reference. No H20, N40, old fixed retention, duplicated brake hub or former 20 kg traction allowance is added to the proposed assembly. No change to the public BOM. A second dedicated set of A packs adds $1,299.98, a third another $1,299.98. An additional desk-only upper kit adds $649.99 only if no charged unit is available. Identical references are not permission to cross-connect or parallel.

A/B/C are mutually exclusive in S46 working coordinates. In the body sidecar remove the 104 nonblank CAD IDs from inputs/retired.csv **except keep K24_SL09_hub geometry**. The file has 105 nonblank IDs before that exception. Add one STEP set in place. The sidecar checksum pins this design to a specific working snapshot. The fixtures are offboard alternatives, used one at a time. No supplier files are reused. Keep all other S46 bodies. The front tray, upper arm and whip remain parked. Keep D24, the wheel stations, original lower skirts and usable lower shell returns. Replace 16 wheel crown and trim features with packaging studies that need sculpted ivory and navy shells, orange seams, fasteners and service doors. They are not visual approval renders. A has the least height above the left wheel, Z479 versus Z746 B or Z604 C. The 812.8 mm door test projects each retained and added part's conservative bounds. At +10° B exceeds one jamb by 15.53 mm on axis. No sweep with moving arm, person, door leaf, guards or hand clearance is certified.

Mass starts from the S46 panel-only 500 g shoulder case 103.07483 kg plus 17 signed finish changes, then subtracts the retired rows. The 103.017 kg pre-panel starting figure has a conditional 0.1281535 kg hub included on top of the 530 g body. Under the inclusive-hub reading the L24 nominal head drops from about 6.080 to 5.952 kg. Keep the 0.929 kg remaining upper allowances and 0.20 kg remote drive allowance. Add 128.15 g back at Z903 if the supplier confirms a separate hub weight. The old 103.447 shoulder option was not substituted. Neither brake arrangement survives the shock screen. No mass credit for extra machining or thinning.

The CAD ledger includes four placeholder wheel masses, 2.1 kg drive protection including a first contactor pair, 1.05 kg power wiring, 2 kg wheel restraint allowance and 850 g hardware. See tables/mass.csv. Those lower bounds are 101.56, 112.83 and 110.53 kg. tables/contactors.csv adds a distinct 0.92 kg for the upper pair and another 0.92 kg for C's extra drive pair at a provisional central Z420. Unmodeled protected panels, roots and cooling can raise these numbers. 24 V auxiliaries still need reserved physical space. The A loss-concentrated corner requires 28.46 N·m after correction versus 23.6, B 31.73, C 30.46. The calculation uses a 6.35 mm lip, 67.5 mm radius, 1.5 multiplier and 0.055 drag. It gives the most-loaded corner the lesser of its two axle/side sums, compared with bilinear sharing. Neither support distribution is measured. No offset change rescues a battery study. Single-corner loss and safe restraint remain open.

## Energy decision

All schedules evaluate the same 46 L24 spring-full reference legs and 1,246 stages, including simultaneous arm work, scans and actual 14 W release while yaw moves. The warm 372/493/1,214 Wh earlier comparison was a different holding assumption. The reproduced 42 V full-release upper results before growth are 379.56, 503.50 and 1,236.09 Wh. Yaw at 1.65 N·m with 30°/s movement uses copper, shaft and conversion loss. Stationary yaw requires verified independent restraint. A free coast or assumed zero idle power cannot replace it.

Worst illustrative A sensitivity below uses 42 V constant open circuit, 0.15 Ω, 0.2 V fixed, +10 W per island and incremental 14 W per wheel on moving/restart bins through 85% conversion. These wheel coils are an extra stress test on top of budgets already intended to include braking. No such coil has been approved. Each 30 Ah source separately budgets 30 × 0.75 × 0.80 = 18 Ah. The 0.65 capacity stress gives 15.6 Ah. These are operating targets, not demonstrated usable capacity before undervoltage.

| Case | Warm U / D, Ah | Stress U / D, Ah | Interpretation |
|---|---:|---:|---|
| 3 h mixed | 9.77 / 8.50 | 14.24 / 12.03 | Energy plausible only |
| 4 h mixed | 12.97 / 11.35 | 18.93 / 16.07 | Stressed upper short by 0.93 Ah |
| 24 rooms without stop | 31.36 / 22.20 | 44.73 / 31.65 | Both fail |
| Three eight-room legs, delay on last | 13.54 / 9.17 | 19.39 / 12.99 | Warm energy possible, stress fails |
| Three legs then attended desk export | see desk.csv | 16.53 / 12.99 | +1.47 Ah normal reserve, −0.93 Ah reduced |

The uninterrupted target spans 469.38 min, three floors, 24 unique rooms and six revisits, ordinary contact tasks, three elevator events, 111 starts for movement, 30 min delay, retreat, quality checks, deliberate review and one authorized export. Use stages.csv for additive buckets rather than execution order. Stopping adds 30 powered min per continuation for another startup/localization, retreat, isolated shutdown, return, overlap check and four restart allowances. The earlier standalone 235.46 min eight-room outing repeats global overhead and is not one-third of a linked schedule. Never double-count the review, export or retreat. A linked return presumes accessible level service locations and known approach distances. If those are absent the model is invalid.

The attended desk option keeps the late delay in the third leg, defers the single review/export until parked and isolated, includes another start and shutdown worth 5 min and retains conservative traction export watts in the final field leg. No data-processing energy disappears. The stressed A desk schedule at 42 V uses 14.24, 15.08, 16.53 and 3.24 upper Ah respectively. Assuming 30 min unpowered handling per change and all supplies precharged, elapsed time is 624.38 min. Alternating two sets with a dedicated charger per island gives 818.02 min. Recharging on each stop gives 1,448.00 min. At a flat 45 V and 0.10 Ω the same worst leg is 15.27 Ah, just 0.33 Ah under the reduced budget and still unverified. Retain six four-room legs as an expensive attendance fallback, 769.38 min precharged or 1,056.75 alternating in A. None of these replaces uninterrupted autonomous operation.

Model partial replenishment at 3.75 effective A for B30 and 8 A for LT plus 30 min taper per depleted set. Concurrent isolated chargers assumed. Two-set wait after the first stop is the excess over the next powered leg. Use 7 h per full B30 cycle until actual charging, cool-down, storage and restart evidence exists. B is a time comparison only. Modeled future unattended dwell adds 12 min per event plus charge time. There is no docking interface or permission to charge. Any resumed workflow must keep unique floor plus room IDs, revisits and incomplete coverage, deny inaccessible spaces, check approvals and never finalize a partial export. No collection, host access or motion is implemented.

## Reproduce

Use CadQuery 2.7.0 with a matching OCP build. From this directory run these commands in order on a copy. The frozen body ZIP is a separate companion. All Python here is offline design verification.

```
python -B base.py /path/to/SPARK-1-EE47-body.zip
python -B layout.py /path/to/SPARK-1-EE47-body.zip
python -B power.py
python -B service.py
python -B fixture.py
python -B narrow.py /path/to/SPARK-1-G46-frozen.zip
python -B series.py
python -B verify.py /path/to/SPARK-1-EE47-body.zip
```

STEP re-export may change header timestamps. Compare ordered solid volumes and result tables. See INTERFACE.md, SOURCES.md and delta.csv for assembly and source limits. inputs/evidence.csv records the full-study digests of the compact extracted tables. Use the exact supplied excerpts for replay. No public repository, purchasing, fabrication or power action.
