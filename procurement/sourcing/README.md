# Vehicle purchasing evidence for S33

Reviewed 2026-12-25. The [102-row comparison](buy-review.csv) covers every unpriced vehicle row classified as Buy (93) or Buy / fabricate (9) in the reviewed BOM. The source BOM had SHA-256 `e4e2b4c2443b7e2591563097348b3f8d2cd4b88d04e4a97ec692130f59ad3a5c`. Join by `line_id`. Existing CAD, safety holds and engineering decisions remain in force.

**The $702.32 comparison depends on unconfirmed parts.** Only $34.46 covers the two named electrical items below. Prices exclude taxes, freight, minimum cart charges, tooling, fabrication and qualification. This review establishes neither a total cost nor a purchasing list.

| Eligibility | Rows | Conditional USD | Interpretation |
|---|---:|---:|---|
| matched | 2 | 34.46 | Eight WAGO splices at $0.62 each and one Adafruit BNO085 at $29.50. Check conductor layout and sensor fit. |
| indexed | 6 | 19.48 | Named Accu fasteners with search-index tier prices. Confirm stock and price. |
| candidate | 41 | 648.38 | Possible variants or dimension-based comparisons. Includes four Omron sockets at $52.84, a $139.42 dock and $48.98 NIC plus cable set. |
| stock | 3 | — | Existing pack could cover demand if its geometry and grade qualify. |
| partial | 5 | — | One component per unfinished assembly. $796.77 in separate examples includes a $575.85 arm converter and a $181.55 stop station. Neither completes its circuit. |
| alternative | 6 | — | $22.85 in examples with different specifications or unavailable stock. |
| rejected | 7 | — | Head diameters or insert envelopes conflict. Distinguish insert OD from pilot hole size before reconsideration. |
| minimum | 1 | — | PWR-06 shows a 13-unit break of $2,749.82. No one-piece offer verified. |
| quantity | 3 | — | Per-piece examples only. Sensor counts and protective features remain open. |
| quote | 4 | — | The two Nanotec drives, two cable types and extended-lead rotary assembly lack verified public US prices for the exact requirements. |
| mixed | 18 | — | A bundle, shared item or engineering decision prevents a supported extension. |
| open | 5 | — | No verified compatible US offer. |
| service | 1 | — | Board files and assembly inspection requirements still needed. |

## How to reproduce the comparison

- Keep the original requested quantity and unit. Catalog `unit_price` refers to an entire order unit. For a shared offer add the eligible pieces in its pool and round up to whole packs. Apply the price once to the owner. For example S30-B203 and S30-B225 use 4 and 16 screws, one 20-piece pack costing $2.49 if both seats qualify.
- Sum `extended_price` only within the chosen eligibility classes. Of 49 conditionally priced rows, 38 carry positive amounts and 11 share their owner's purchase. Zero marks pooled cost. A blank is unresolved or excluded. The `reference_only` column contains separate partial and alternative examples and must stay out of the sum.
- The three existing 100-piece packs ME-14, ME-22 and ME-19 would use 22, 10 and 10 pieces respectively after pooling. They already appear in the source BOM. The 82 possible 80/20 nuts on FR-015 and FR-068 exclude 38 identified 14122 positions. Verify slot geometry and load path first.
- Exclude earlier comparisons and detached fixtures. Check `overlap_line` for related item IDs and resolve shared kits or accessories before promoting a price. USB-01 may already include a usable lead. USB-06 uses one $40.99 adapter and one $7.99 lead. No host connectivity, audio exclusion, braking or power operation has been qualified.
- The `evidence_method` column distinguishes product or category pages (page), indexed listing text (indexed), existing pack evidence (baseline), documentation (manual) and unresolved searches. Of the conditional comparison, $227.48 comes from pages and $474.84 from indexed listings. Recheck current US tier, minimum, stock, revision and exact fit. The review date records research time, not a seller guarantee. No supplier was contacted and no order was placed.
