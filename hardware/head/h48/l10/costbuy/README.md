# Head purchase crosswalk • 2026-12-25

**Budget comparison only.** The [line map](map.csv) preserves the 106 Vehicle Head purchase IDs, counts and units from the root BOM snapshot. Selection uses 105 Buy, one Buy and machine and zero Buy/fabricate. The [bundle register](bundles.csv) groups matching offers once. Neither changes the baseline or authorizes ordering, assembly or operation.

## Partial cost

| Scope | Rows | USD for whole offers |
|---|---:|---:|
| Canonical priced rows | 40 | 333.9329 |
| Additional supplier listings | 4 | 16.36 |
| Additional commercial comparisons | 55 | 136.77 |
| Combined priced scope | 99 | 487.0629 |

The USD 153.13 addition is provisional. Of the original 40 priced lines, 14 historical allowances contribute USD 68.2804. Classify each source row before pooling. The yaw and mast Picos share an $8 order, of which $4 belongs to historical E-Y-PICO and $4 to catalog S30-B007. Allocating all 99 prices to installed quantities gives USD 454.8829. Two more lines have **INR 460** of separate references with no currency conversion. Five remain unpriced. These amounts exclude freight, tax adjustments, inspection, hardware modifications, additional operations and unresolved requirements.

**Do not add these totals** to the original BOM, the alternative L9 register or the bundle register. The 93 S30 rows were matched by ID, quantity and unit to [S30](../../l9/bom/S30.csv). The 30 common S30 price lines match [whole offers](../../l9/bom/stock.csv). Use the canonical S30 selection. In particular, omit the alternative regulator arrangement, unavailable mast kit and other out-of-scope rows. The other 13 rows are electrical requirements. Keep the mast and stationary yaw Picos separate. The two ISO7720FDR sites are distinct. The stationary audio Pico stays outside this subtotal.

## How to audit the numbers

1. Filter the root BOM by Head, Vehicle and the three purchase classifications above. Match line_id to map.csv. The original reference and unit prices remain in the root BOM. checked_date records the review date. Cached supplier pages and historical unit values require rechecking. Currency on international dollar listings is assumed USD. Stock and delivery remain open.
2. Filter by pricing_basis before using any comparison. A commercial allowance uses a real supplier offer as a cost proxy. Material, grade, dimensions, availability or design selection can still prevent substitution. Compare the proposed mpn with the canonical part_reference. No allowance changes a rejected fit into an accepted one.
3. For each bundle, sum quantity and divide by pack_qty, rounding orders up. Multiply by pack_price_usd. For B014 count five usable yellow lamps per mixed pack of 25. B020 orders twelve groups of five at the 50+ rate. Equal part, supplier, pack and rate share an offer. Accu volume breaks use the combined quantity where applicable. All other prices apply to the stated order basis.
4. Sum bundle_charge_usd once across the map, or order_usd once across the 84 groups. Only the first row bears each order charge. A zero on a later line indicates shared stock. TBD is never a free part. allocated_usd apportions only the pieces used.

The four X06–X09 review screws are outside scope. The B204 comparator sells singly at USD 0.06. X10–X13 are also outside scope and could draw four inserts from the B206 surplus without another pack. Confirm all station assignments before pooling. No repeated payment for the dial board or the privacy board. E-PCBA covers only assembly and inspection. B018/B019 are separate bare-board rows. B020–B034 cover the 129 [placements](../../l8/bom/placements.csv). Replace overlapping entries if a turnkey price is used.

## Unresolved items

* S30-B043 requires a Senring quote covering the actual termination, conductor reach and rotating DC limits. Keep E-Y1 open until a complete isolator and driver combination is specified. Obtain E-PCBA process terms for both board variants. B200 needs a priced pin with verified fit and retention. B228 needs a low enough head and actual terms.
* B220 and B229 remain INR comparisons only. Verify kit contents and thread availability. The pulley price B041 covers the blank only. Do not treat it as a machined price.
* Bolt Depot M3 socket heads can reach Ø5.68 against some Ø5.4 gauges. Reject oversized heads and validate the conical seats separately. N02/N04 use a class 12.9 price reference only. The specified backup grade and actual backing still control. For M2 and M2.5 inserts the nominal pilot matches the model diameter but the knurl is larger. Test walls, retention, heat and tool access before substitution.

Root BOM file SHA-256 at review was e4e2b4c2443b7e2591563097348b3f8d2cd4b88d04e4a97ec692130f59ad3a5c. Source links identify supplier references. No supplier files are included.
