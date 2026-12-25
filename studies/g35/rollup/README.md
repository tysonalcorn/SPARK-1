# S30 · From CAD records to cost estimates

**The 508 unpriced vehicle rows include 58 print families, four cut-stock details and 83 purchase reviews.** A family may cover several pieces. Conversely, many CAD solids can represent one purchased module. The [vehicle index](tables/disposition.csv) retains every original ID, quantity, unit and price status. [Families](tables/families.csv) gathers all 508 open rows by potential work package. [Route counts](tables/route-counts.csv) show the subtotals. These classifications are review suggestions. All release holds remain in force.

The 591 Vehicle lines account for 1,931 CAD positions. Another [102 positions on 21 lines](tables/excluded.csv) belong to excluded scopes, completing the 2,033-position audit. Examples include fit gauges and earlier comparisons. Grouping does not resolve every missing price. The motor row still needs a quote for two units despite its 14 CAD records, while the head's RGB ring has one comparison price for 25 records.

## Print the material budget once

All 62 candidate meshes enter the calculation once through the CAD ownership map. They include 38 explicit Print candidate IDs plus 11 Review and nine Fabricate IDs. Those 58 IDs account for 36 shell, 19 head, five arm and two survey meshes. Do not apply an additional fabrication allowance for those same parts or add the historical ME-SK05 through ME-SK08 feed references again.

| PETG Pro group | Meshes | Historical feed | Whole 1 kg spools at 90% usable |
|---|---:|---:|---:|
| Ink | 3 | 39.9005 g | 1 |
| Ivory | 45 | 4,865.2627 g | 6 |
| Navy | 11 | 665.6290 g | 1 |
| Steel | 3 | 165.8227 g | 1 |
| **Total** | **62** | **5,736.6149 g** | **9** |

The [manufacturer's US listing](https://store.inslogic3d.com/products/petg-pro-filament) for Inslogic PETG Pro 1.75 mm, 1 kg with spool, showed **USD 21.99** on 2026-12-25. This is a price comparison. The registered color labels, optical characteristics, printer profile, spool fit, grade and exact color availability need qualification. No filament purchase price was already in the Vehicle subtotal.

The [yield scenarios](tables/print-cost.csv) assume no existing stock, no sharing between colors and round up per color. Select just one scenario. At 90% yield, nine spools cost **$197.91**. Scaling 165.527 historical machine hours by the same yield gives 183.919 hours. The modeled electrical allowance is **$5.30** at an assumed 180 W average and $0.16/kWh. Eight active minutes per successful mesh for setup, removal and initial inspection gives 8 h 16 min of home labor, worth $206.67 at an illustrative $25/h if valued separately. At 80% yield a seventh ivory spool pushes material to $219.90. No proven print times or measured consumption. Allow more for separate coupons, support changes, machine wear, drying, corrective work and finishing.

## Raw stock and machining

- **ME-ST01 and ME-ST02** already count one 2 m profile and one supplier cut. FR-004 through FR-007 consume 3 × 84 + 3 × 104 + 6 × 230 = 1,944 mm. Twelve 3 mm kerfs and 10 mm total end trim would leave 10 mm. The stock comparison depends on section identity. Machining and inspection remain additional.
- **STR-03** includes one [7075-T651 plate](https://www.onlinemetals.com/en/buy/aluminum/1-aluminum-plate-7075-t651/pid/9714) measuring 914.4 × 304.8 × 25.4 mm. A [possible shared layout](tables/plate-layout.csv) reserves four 667 mm upright blanks and one 224 × 274 × 20 mm blank for FR-012. This includes nominal 2 mm per finished face, 3 mm between blanks and 5 mm edge margins. The second rough area begins at X675. Reuse requires compatible alloy, temper, grain direction, stock tolerances, clamping, flatness after machining and approved drawings. If it fails, FR-012 stock stays separately unpriced.
- **STR-04** already includes one [4140 comparison bar](https://www.onlinemetals.com/en/buy/alloy-steel/0-625-carbon-steel-round-bar-4140-cold-finish-heat-treated/pid/mp-00002456). Six 19.6 mm pieces plus 2 mm facing and 3 mm kerf each and 10 mm end trim consume 157.6 mm of 304.8 mm. Verify radial cleanup from Ø15.875 to Ø15 mm, finish and load suitability.

[Operation allowances](tables/operation-cost.csv) cover just seven lines, with setup by lot, machining or cut time per piece and inspection time per piece. The assumptions reserve longer setups and repeated passes for slotted uprights and two-face deck work, turning plus threading for barrels and a short saw/deburr cycle for extrusion cuts. The **1,409 minutes** total costs **$1,761.25 to $3,522.50** at assumed blended shop rates of $75 to $150/hour. The $100/hour case rounds each line before summing to $2,348.35. These are budgeting scenarios, with neither supplier quotes nor validated cycle times. No duplicate raw material or blanket SHOP-01 charge. Programming changes, fixtures, certification, coatings, scrap, other assemblies and physical qualification still need separate estimates. Price only the selected architecture.

## Packs and combined quotes

[Pack balances](tables/pack-balance.csv) track demand against existing comparison pack quantities. Potential reuse of ME-14, ME-22 and ME-19 for S30-B185, B192 and B193 respectively remains conditional. Verify dimensions, head style, grade, thread, engagement, corrosion exposure and access before any reuse credit. Consolidate the two M3 × 10 DIN 912 requests B173 and B178 only after checking both seating requirements. Keep 38 named 14122 T-nuts separate from 82 dimensional lookalikes. Confirm connector and kit contents before counting separate hardware. E-PCBA covers assembly service, with the two bare boards B018 and B019 and components accounted for separately. Reconcile all three before using a turnkey price.

## Reproduce

Run `python3 -B rollup.py REPOSITORY_ROOT NEW_OUTPUT_DIRECTORY` from this folder. Use a fresh output path. The standard-library script checks hashes of the four input tables and fails on a changed baseline. Reconcile counts, units, mappings and assumptions before advancing the pins. It never edits the register. Repeated extensions in the output are lookup data only. Keep raw price, allowances and alternatives separate. The partial $5,662.66 Vehicle comparison remains unchanged. No fabrication, purchase or operating approval.
