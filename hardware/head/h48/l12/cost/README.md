# Head and fixed audio cost audit

**Decision for one parked S30, USD, 2026-12-25 UTC.** Keep the [L11 owner comparison](../../l11/home/README.md) of **$8,901.18** as a planning reference. Pursue a consolidated shop schedule and thinner crown blank first. The lowest directly compared unchanged-geometry plan is **$7,798.15** under internal cost assumptions. External billing on that route gives **$9,302.44**. Neither is a quote. These partials already include the head purchases and stationary audio. Do not sum them with any other system or whole-vehicle estimate.

## What drives the difference

| One-off work, including its stock | L11 | Grouped cost | External metal rate |
|---|---:|---:|---:|
| Plate | 2,523.33 | 2,207.14 | 2,841.13 |
| Square bar | 1,590.26 | 1,419.07 | 1,802.39 |
| Pins | 720.10 | 570.87 | 764.48 |
| Large turned parts | 641.74 | 546.47 | 684.76 |
| Formed parts | 240.54 | 224.11 | 309.44 |
| F3 neck only | 559.06 | 422.22 | 497.54 |
| Paid PETG | 616.85 | 473.40 | 473.40 |
| Unchanged purchases, owner run, audio and other processes | 2,009.30 | 2,009.30 | 2,009.30 |
| **Partial before thinner stock** | **8,901.18** | **7,872.58** | **9,382.45** |

[Audit](audit.csv) reconciles $1,708.87 purchases and raw allowances, $4,896.61 loaded labor, $2,258.90 equipment and $36.79 guard profiling and owner running costs before rounding. The purchased groups include $60.99 audio electronics and hardware inside $548.39 combined buys. The other $568.36 audio cost excludes those buys and removes the dark filament allocation already charged in pooled stock. Original setup hours sit inside paid hours. Machine and operator time overlap.

[Metal labor](labor.csv) does **not** support a blanket setup discount. The first six batches move from 32.50 setup hours to 19.87 programming plus 14.68 on-machine setup. The modeled saving depends on cutting attendance falling from 37.56 to 21.59 hours and finishing from 18.89 to 15.97 hours. Occupied machine time including setups falls from 47.22 to 41.85 hours. These judgments assume usable drawings, established tools, repeatable fixtures, stock saw access and shared first-article work. One-off work may require much more.

- [Process sensitivity](cases.csv) keeps the same full lots. Doubling per-code programming and fixture time raises the estimate to $9,409.80. Halving removal rate gives $8,711.62. Losing billet saw trimming gives $8,595.27. The combined constraint case uses 1.5× shared and per-code setup, 70% removal rate, 80% yield and double additional inspection. It reaches $9,826.98 internally or $12,114.78 at external rates. These tests do not bound unknowns.
- Retain the [L10 wage and capacity assumptions](https://github.com/tysonalcorn/SPARK-1/blob/7637ac60ade4de3295843c39e505424480a096f1/hardware/head/h48/l10/costmake/README.md) for a comparable internal estimate. The [BLS wage reference](https://www.bls.gov/OOH/production/machinists-and-tool-and-die-makers.htm) underpins $28.25/h with a planning uplift of 35%. The external comparison replaces all six metal families' machine and labor charges with [Illinois Tech published rates](https://www.iit.edu/machine-shop/about), modeled as 19.87 programming hours at $85 plus 57.82 nonoverlapping shop hours at $75, including manual finishing. Confirm how programming is billed, eligibility, minimums, material and delivery. At $85/h programming, the other rate must fall below **$66.68/h** to beat L11 before supply changes.

## Reprice a design change

[Code table](code.csv) contains 120 mapped head lines and 12 review prints, cross-checked against 253 CAD occurrences. There are 78 independently repriced codes. Each row covers **all** listed copies. Minutes precede retry factors. The [group table](groups.csv) uses disjoint sets. Blank lines in the pricing columns retain the source batch. Zero allocated credit never implies a free part.

1. Subtract repeat work only for deleted operations. Credit code setup only if its entire drawing, fixture and first article disappear. The family setup stays. A changed drawing often consumes fresh programming and inspection.
2. Add replacement lot, adapters, machining, paid inspection, integration and any newly required equipment. Repack every affected stock family jointly. Group stock columns are isolated deletion sensitivities, never cumulative. [Original blank reservations](https://github.com/tysonalcorn/SPARK-1/blob/7637ac60ade4de3295843c39e505424480a096f1/hardware/head/h48/l10/costmake/blanks.csv) and [full lot prices](../../l11/home/stock.csv) remain the basis. Use the script's combined omission check for alternatives.
3. Require the same function, tolerances, interfaces and qualification. Savings vanish if replacement and new verification exceed the removed scope. No independent safety part may simply be omitted.

| Scope | Repeat USD | Code setup USD | Process ceiling USD |
|---|---:|---:|---:|
| B105 / B106 lower and upper stays | 190.98 | 76.94 | 267.92 |
| B107 / B108 base and crown | 344.44 | 113.61 | 458.05 |
| B109 conical seats | 68.33 | 23.39 | 91.72 |
| B170 guard pins, independent of B109 | 88.14 | 19.82 | 107.95 |
| B128–130, B142–144 yaw centre | 289.82 | 224.46 | 514.28 |
| B131–135, B139–141 pinion | 234.35 | 184.89 | 419.24 |
| B087–090 and B092 compute mounts | 117.39 | 77.28 | 194.67 |

- All 14 yaw and pinion codes together release at most $933.51 process. If their replacements use no square stock, 331.35 mm remains and [18-inch bar](https://noxmetals.com/products/6061-t6511-flat-bar-4x4x12-inch) saves another $49.55 versus 24 inches. The same threshold arises for stays alone. Removing both sets requires a fresh calculation. B170 alone could save one $18.43 small rod only after rechecking grade, cutting ends and retained coupon requirements.
- The 12 compute posts alone account for $106.39. Check exact threads, mounts, insulation and thermal clearance before comparing standard replacements. B071 privacy and B085 iris posts are separate. B091/B101 insulating spacers remain with soft parts. FR4 includes $12.24 conditional B019 and B097 substrates. B018, assembly and inspection still need pricing. Remove overlapping substrates and components if pricing turnkey assembly.
- Keep the nine detached [owner shell candidates](../../l11/home/shell.csv) unchanged at 39.18 machine hours and 3.10 active hours, subject to all L11 holds. Paid printing budgets five compatible color setups of 20 minutes, eight minutes per body for 22 pieces and 4% attendance. Use 1.27 g/cm³ × 1.25 reserve / 0.85 yield at 18 g/h. B065 and B156 combined could release only $11.35 if purely cosmetic. An extra spool alone could exceed that. Keep load-bearing, protective, optical, airflow, sensor and privacy work with qualified providers.

## Process assumptions

The [calculator](process.py) is a planning model without CAM, machine trials or supplier estimates. The time floors below presume scheduling together by stock and tools. The code-specific minute entries are assumptions. Re-estimate if a mirrored feature needs a separate program or fixture.

- Shared preparation plus fixture minutes are 30 + 45 each for plate and bar, 20 + 35 each for pin and large turning, 20 + 40 forming and 20 + 30 for F3. Programming includes drawings and offline checks. Fixture minutes consume both operator and equipment. Add row-level programming and setup for each code, including different stay heights.
- Divide blank less net volume by 10 cm³/min for aluminum and 3 cm³/min for steel. These are assumed effective rates, not cutting instructions. [Sandvik milling definitions](https://cdn.sandvik.coromant.com/files/sitecollectiondocuments/services/metal-cutting-e-learning/formulas-and-definitions/formulas-and-deinitions-for-milling-metric-enu.pdf#page=1) establish the volume-rate relationship. Add feature minutes for contours, holes and secondary cuts. Run time is roughing plus features divided by 0.90 yield. Apply the same yield to hand finishing, saw handling, gauging and extra checks. No reject stock is included.
- Internal machine rate is $45/h milling and $35/h turning or forming. Paid time includes programming, occupied setup, manual work and 70% of plate, 80% of bar and F3, 90% of pin and 100% of other metal run time. Print machine rate is $1/h. Additional inspection minutes represent thin walls, fit or critical surfaces. Distortion demands tool access, progressive machining and free-state inspection as described in [Harvey's thin-wall guidance](https://www.harveyperformance.com/in-the-loupe/thin-wall-milling-accuracy/). They confer no guarantee of flatness.
- Count full plate thickness and full round sections. For bar and F3, charge stock at full section but assume secondary sawing to reserved width plus 3 mm and remaining cross-section depth plus 6 mm, capped at supplied dimensions. Reconstruct the cross section from [actual bounds](../../../../../cad/parts.csv). When the shortest axis runs along the bar, using that axis again as depth understates machining. For B084 the finished box is 95 × 95 × 51.5 mm. No scrap credit. Formed items have no allocated sheet stock, so feature and forming time alone are modeled.
- Still open are B142 tooth generation, B117/B139 broaching, thread gauging, blank access, pitch and yaw bearing fits, heat treatment, hardness, safe forming of B170, proof retention and physical inspection. F3 is included once. Reprice any alternate rail from scratch before replacing it. Keep the [L11 exclusions](../../l11/home/README.md), including protective controls, wiring, qualified rotary interface, mute, final assembly, shipping, taxes and margin.

## Same finished plates, different stock

[Deck comparison](deck.csv) retains the full feature and distortion budgets. Rebuild the original shelf order after each exclusion using 304.8 mm width. For straight bars use total lengths and for small rods use first-fit decreasing. Compare published lot lengths only when at least 6 mm end allowance remains for plate and square bar. Rod lengths already include individual cut allowances. Confirm grip and kerf independently.

- Move B108 alone to [¼-inch 6061-T651](https://noxmetals.com/products/6061-t651-plate-0-25x12x12-inch?compliance=dfars), selecting 12 × 18 in at $75.62. The remaining [½-inch plate](https://noxmetals.com/products/6061-t651-plate-0-5x12x48-inch?compliance=dfars) needs 695.29 mm, reducing 48 in to 36 in and saving $93.83. Remove 580.0 cm³ less, retain 15 minutes additional paid fixture occupancy and save **$74.43** on balance. Only 4.35 mm remains across the stock width beyond the 300.45 mm reserved width. Confirm holding, facing depth, flatness, trim and remaining thickness before relying on this route.
- B107 alone on [⅜-inch 6061-T651](https://noxmetals.com/products/6061-t651-plate-0-375x12x12-inch?compliance=dfars), selecting 12 × 18 in at $108.70, adds $10.74. Changing both saves $63.68. The shared metal basket still exceeds the $180 supplier minimum. Pricing snapshots can change. Require material certificates and supplier tolerance review.

## Reproduce locally

Run `python3 -B process.py` here to byte-check all six CSVs. Only `--write` regenerates them. To compute a deletion ceiling for both yaw groups together, run

```sh
python3 -B process.py --omit B128,B129,B130,B142,B143,B144,B131,B132,B133,B134,B135,B139,B140,B141
```

The omission option reports a hypothetical process credit and a separate potential stock change. It does not modify the BOM, remove a guard, release a design or authorize a build.

## Parked K10 and stay reconciliation

The [L12 parked loader](../head.py) includes K10. All headline scenarios above use S30 and F3 for like-for-like comparison with L11. Before applying L12 design changes, replace the F3 batch once, using the [neck alternatives](https://github.com/tysonalcorn/SPARK-1/blob/7637ac60ade4de3295843c39e505424480a096f1/hardware/head/h48/l10/costmake/batches.csv).

| Measure | L11 | Grouped | External rate sensitivity |
|---|---:|---:|---:|
| Less F3 | −559.06 | −422.22 | −497.54 |
| Add K10 and K05 once, carried proxy | 969.74 | 969.74 | 969.74 |
| Net neck adjustment | +410.68 | +547.52 | +472.20 |

Thus the grouped reference becomes approximately **$8,420.10 before changing stays or other parts**. The neck remains an unrepriced proxy in every column. Require certified material, machining and inspection pricing. No K03 or K06 allowance. Recheck K05 offcut availability if the pin basket changes.

[Stay substitutions](../results/stays.csv) remove B105, B106 and B109. Their joint process ceiling is $359.64 plus a conditional $49.55 stock threshold. The independent B170 pins remain. Replace the old [head offer](https://github.com/tysonalcorn/SPARK-1/blob/7637ac60ade4de3295843c39e505424480a096f1/hardware/head/h48/l10/head-offers.csv) charges B171 ($5.84), B172 ($2.64) and B175 ($0.72). Release only 16 × $0.06 of B225, leaving four B203 pieces in the same order. Total released offer allowances $10.16. Check new M3 × 10 against existing shared demand. Add new stock, four machined members, hardware and all proving costs before claiming any saving. No approval for these substitutes. Keep the [board support study](../make/README.md) at zero credit.


The [parked stay calculation](parked.md) now prices the four one-piece members. Use [parked.csv](parked.csv) directly for that comparison. Its rows already contain the applicable K10 adjustment and stay deltas. The [signed stay-only changes](stay-delta.csv) leave both new Accu purchases unpriced.
