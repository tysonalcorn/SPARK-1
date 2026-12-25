# Hardware pricing for the parked head

The [line map](line-map.csv) covers the 56 unpriced Vehicle Buy lines from S30-B171 through S30-B230. The [supplier comparisons](price-comparison.csv) group them by stock unit. Prices are U.S. dollar references observed on 2026-12-25 from indexed retailer listings and the dated arm stock register. Confirm current stock, pricing, taxes, shipping and compatibility before any purchasing decision.

| Source | Mapped lines | Pieces installed in CAD | Comparison |
|---|---:|---:|---:|
| Bolt Depot nuts, sold by piece | 4 | 30 | $2.10 |
| Bolt Depot socket screws, sold by piece | 29 | 103 | $14.86 |
| Filastruder CNC Kitchen insert packs | 6 | 22 | $33.90 |
| Existing AFT packs, conditional sharing | 3 | 10 | $24.93 already counted |
| No selected comparison | 14 | See map | TBD |

The first three rows total $50.86 across 25 comparison lines. **Do not add that subtotal to Vehicle.** The [four optional nut price replacements](nut-price-replacements.csv) use only the first row. Replace matching IDs once after review. Never append those IDs. The other 52 lines keep their current price holds.

* [M3 nut 4773](https://boltdepot.com/Product-Details?product=4773) lists 5.32–5.50 mm across flats and 2.15–2.40 mm tall. [M2 nut 7362](https://boltdepot.com/Product-Details?product=7362) lists 3.82–4.00 mm and 1.35–1.60 mm. Maxima match the 30 nominal CAD bounds to within 0.002 mm including rounding. This is drawing precision only. Confirm mating threads, grade, tool access, retention and resistance to spin at minimum nut size.
* All 29 socket screw rows have catalog head maxima larger than the modeled heads. For example [6382](https://boltdepot.com/Product-Details?product=6382) reaches 5.68 mm against 5.50 and 5.40 mm gauges. The map records excess **diameter**. Verify actual recess and tool clearance, length, grade, seat, finish and thread runout before any substitution. Head dimensions alone cannot prove interference. Keep B171 and B177 rejected as drop-ins and leave the B225 seat unresolved.
* The insert references cover nine M2, nine M2.5 and four M3 positions in three packs of 100, with 278 pieces left. Verify knurl diameter, pilot, printed boss, process, creep and pullout before part selection.
* ME-14 could cover B185, ME-22 could cover B192 and ME-19 could cover B193. The prior 100-piece packs would retain 78, 90 and 90 pieces respectively if approved. Count each parent pack once. Check partial thread engagement on ME-14 especially. The [M3 × 28 arm reference](https://accu-components.com/us/metric-coarse-socket-cap-head-screws/716638-ZS700M3CX28S-20) remains unpriced.

Run `python -B compare.py PROJECT_ROOT` against the matching source register. The script checks the input digest, quantities and CAD identifiers and regenerates the three CSVs next to itself. Original analysis under the project MIT license. No vendor assets or physical tests.
