# Head and stationary audio • procurement handoff

**For one S30 comparison, USD unless stated, reviewed 2026-12-25 UTC.** Keep the canonical register intact. No quotes, purchasing, stock reservation, fabrication or powered operation. There is no complete vehicle price. Listed prices can be cached. Currency, pack minimums, availability, grade, tolerances, tax and delivery require rechecking.

[Decision index](order-index.csv) keeps all 21 canonical fields and every Head and Audio ID. It includes the 279 Vehicle rows with 807 CAD occurrences, plus nine other rows with 59 occurrences excluded from cost. The 866 distinct occurrences resolve once in the public parts table. The Head crosswalk uses the S30 selection of [coverage.csv](../l9/bom/coverage.csv). Do not combine the later head or common-body totals. Electronics lines with no CAD retain empty ID sets.

## Why 232 Vehicle rows had no price

| Original gap | Rows | Disposition |
|---|---:|---|
| Head fabrication | 120 | [15 shared manufacturing batches](costmake/README.md), 241 occurrences, stock, yield, machine and paid time, several incomplete |
| Head purchases | 66 | [Four added listings, 55 commercial allowances, two INR comparisons and five unresolved](costbuy/README.md) |
| Head review | 25 | [12 print allowances, six additional fasteners, four inserts shared from an existing pack and three undefined requirements](review-map.csv) |
| Fixed audio | 21 | [Five purchase comparisons, two stock cuts, 13 allowances and one included terminal assembly](costaudio/README.md) |

The register tracks engineering details and supplier content. For example, S30-B001 maps 17 solids to one computer. A pin header and its processor already belong to that computer. S30-X05 is an iris cup. Its old name is no evidence for a display purchase. Two clamps in the audio model belong to the amplifier terminal. Four new shoe inserts use the same ruthex pack as four lip inserts, leaving 92. Retain the IDs even when no additional order is needed.

## One-off planning comparison

Use [head-offers.csv](head-offers.csv) instead of also charging the underlying [Buy subset](costbuy/bundles.csv). The consolidated table has 85 offer groups for 116 rows, including the ten review hardware occurrences. The original 106 Buy rows include 40 existing USD entries, with historical allowances distinguished. No new cost is claimed for internal review features, and a missing commercial line stays TBD.

| Head, S30 comparison | USD |
|---|---:|
| Existing 40 USD rows, including 68.2804 historical allowances | 333.9329 |
| New listing references | 16.36 |
| Additional commercial allowances | 136.77 |
| Four Bolt Depot 6380 screws plus two 4783 nuts, fit hold | 0.34 |
| Shared manufacturing batches, priced portion only | 8,281.47 |
| Review shell increment after jointly rounding PETG stock | 161.17 |
| **Head partial, plus INR 460 and unresolved work** | **8,930.04** |

[Audio](costaudio/README.md) includes $132.55 for priced references and pooled stock, $59.69 additional allowances and $437.93 service. The $630.17 partial assumes the metal supplier minimum is met across eligible work. Otherwise the documented standalone case is $747.21. With pooled audio the **combined partial is $9,560.22**, calculated before rounding subtotals. This includes existing references. Do not add it to a vehicle subtotal. It is an illustrative paid, one-off shop scenario. The largest cost is making many custom parts. A ±25% time assumption on the core manufacturing batches alone moves the model by about $1,676. It excludes engineering, unassigned parts, freight, qualification and final integration.

The head offer and manufacturing amounts alone before service are $487.4029, $1,578.76 stock and one extra $18.99 spool. These include estimates, shared stock, supplier comparisons and excess material. They are not an order-ready budget. See the [stock reservations](costmake/blanks.csv) before assigning another cut to the same bar.

### Yield, print costs and remaining work

[Review groups](review-groups.csv) treat 12 unique riser, eye support, cheek, lid and skin shapes as provisional prints. Require fit, opaque or reflective material checks and stiffness proof before deciding material. The 682.164 g solid proxy uses 1.27 g/cm³ and S30 volumes. Apply 1.25 support and purge factor and 85% accepted yield. That adds 1,003.182 g to the other 1,111.962 g of PETG demand, or 2,115.144 g pooled. Three 1 kg spools at the [PETG HF comparison](https://us.store.bambulab.com/products/petg-hf?id=654943233990885389) add one spool to the two already charged. Separate colors may require more. Extra 55.73 equipment hours at 18 g/h and $1/h. Paid hands-on allowance is two 20-minute setups and eight minutes for each of 12 pieces at $28.25/h plus 35% burden. The $142.18 time component plus $18.99 stock supersedes the fractional material calculation in review-groups. No slicing or print test assumed.

Keep E-H-PROT, E-H-TAIL and E-Y2 open. Commercial gaps include rotary B043, E-Y1, limit pins B200, tiny fasteners B228 and assembly E-PCBA. N03 upper fasteners are an alternative scope despite four occurrences. The unavailable B010 kit and the B012 stem trial are excluded. The [neck option](neck/BOM.csv) compares another box separately. The K10 rail and relieved washer change adds an estimated $410.68 to the manufacturing case only. The rotor and reliable independent restraints remain mandatory unresolved work.

[Board sensitivity](service-sensitivity.csv) counts 129 [placements](../l8/bom/placements.csv) across D1 and Privacy13. Assume four joints per LED, two for passives and 14/3/6 for the latch, supervisor and load switch. This yields 340 and 47 joints. The [standard JLCPCB service reference](https://jlcpcb.com/help/article/pcb-assembly-price) gives a two-job setup, stencil and SMT example of $68.16 single-sided or $135.70 double-sided at one of each, excluding feeding, component wastage, tooling, inspection, shipment and acceptance. Neither scenario enters the subtotal. Confirm actual routing, sides, panelization, available lots, minimum order, bare-board source and outsourced assembly acceptance. The two-layer FR4 reference elsewhere covers bare board comparisons only.

The independent full-vehicle order study has its own stock allocations and overlaps these estimates. Preserve the corrected one installed battery and 1,944 mm ME-ST01 extrusion quantity when merging. Additional charged packs are spares outside the installed count. No battery or extrusion order is included in this head study. Never add these amounts to another complete-robot rollup.

## L10 stationary changes only

[Survey delta](survey-delta.csv) replaces or adds to the root on integration. SN values map to [native IDs](design/change.csv) with the L10- prefix on delta lines. Retain SENS-01 and SENS-02 prices once on reposition. Fourteen front and two rear skin and trim cuts replace exactly the listed occurrences. Retain two lips and one slot per side unchanged. Replace the two old cap gauges with two M4 screws. Keep SENS-09 for actual-live witness, isolate and shutter verification. Reserve a second protected loom. Avoid double charging electrical's equivalent.

The incremental priced comparisons are **$74.90** including $69 for one further scanner kit, $1.48 for four additional nuts, and $4.42 fasteners. This is gross comparison stock, before unresolved brackets, service catches, wire, print, material, labor and any displaced costs. Keep the alternative USB cord separate. The [two-kit comparison](source/lidar.md) is an alternative to buying a mixed pair. These L10 deltas stay outside the S30 totals.
