# Four one-piece stays on the parked K10 assembly

**USD planning comparison, 2026-12-25 UTC.** The [stay study](../stay.py) trades 56 existing CAD occurrences for 28 replacements. The [new register](../results/stays.csv) weighs 198.119 g versus 191.564 g for the displaced parts. The change adds 6.55 g in CAD and reduces modeled cost at both rates. Keep all assembly and movement on hold.

| Partial for one parked head and fixed audio | Internal cost | External metal rates |
|---|---:|---:|
| S30 owner route, grouped [audit](audit.csv) | 7,872.58 | 9,382.45 |
| Remove F3 once | −422.22 | −497.54 |
| Two K10 rails plus four K05 washers, carried proxy | 969.74 | 969.74 |
| **Parked comparison before stay changes** | **8,420.10** | **9,854.65** |
| B105, B106, B109 process removed | −359.64 | −496.22 |
| Retired hardware allowances and references | −10.16 | −10.16 |
| New 24 in bar and 16 additional M3 caps | 10.08 | 10.08 |
| Four finished stays | 178.44 | 213.33 |
| Unresolved eight countersunk screws, old allowance | 8.48 | 8.48 |
| **Revised parked proxy** | **8,247.29** | **9,580.17** |
| **Saving before other changes** | **172.80** | **274.49** |

The [scenario ledger](parked.csv) calculates before rounding. The two columns compare different costing assumptions. Choose one. Never add a column to a vehicle subtotal. Preserve shared setups and stock purchases unless the actual lot changes.

## Exact scope

- [Signed delta](stay-delta.csv) contains only the seven retired lines and four replacement groups. Installed quantity counts components. The one new bar supplies four stays. The two Accu rows remain TBD. The scenario carries a separate $8.48 proxy from the prior anchors and crown screws. Replace it once with the true combined minimum lot. The original B175 splice caps disappear. Existing B203 still needs four 6381 caps. Existing 6380 demand rises from 6 to 22. No savings for B170 guard pins, yaw, PCB supports or thinner decks.
- [K10 and K05](https://github.com/tysonalcorn/SPARK-1/blob/7637ac60ade4de3295843c39e505424480a096f1/hardware/head/h48/l10/costmake/batches.csv) contribute $819.80 and $149.94 once in both cases. K05 covers the four N9 shim occurrences. The [installed records](../head.py) remove both original F3 plates. These figures use the carried steel comparator pending certified 42CrMo4 +QT rail, washer hardness and supplier pricing. No price is assigned here to optional K03 or K06. The comparison isolates neck and stay substitutions within the existing owner allowance. Other unpriced revisions and unresolved safety work remain outside it.
- [Online Metals 1113](https://www.onlinemetals.com/en/buy/aluminum/0-5-aluminum-square-bar-6061-t6511-extruded/pid/1113) is ½ in 6061-T6511 extruded square. The [size listing](https://www.onlinemetals.com/en/buy/aluminum-square-bar) shows $9.12 for 24 in. Each 97.70 mm part reserves 3 mm kerf and 3 mm combined facing stock. Four consume 414.8 of 609.6 mm, leaving 194.8 mm or 91.1 mm after one retry. Extra rejects, end damage or grip needs may force another lot. Cross section equals nominal 12.70 mm stock. Confirm tolerance, flatness, twist and corner radii before relying on the as-extruded faces.
- [Bolt Depot 6380](https://boltdepot.com/Product-Details?product=6380) is an A2 M3 × 0.5 × 10 socket cap at $0.06 each. Verify seating and protrusion at all 16 locations. [Accu 495099](https://accu-components.com/us/countersunk-socket-head-screws/495099-SSK-M4-12-10-9-Z) M4 × 12 and [495106](https://accu-components.com/us/countersunk-socket-head-screws/495106-SSK-M5-16-10-9-Z) M5 × 16 are DIN 7991 zinc-plated 10.9 candidates, four each. Head angle 90–92°, maximum diameters 8 and 10 mm, drive sizes 2.5 and 3 mm. Published head lengths 2.3 and 2.8 mm differ from the simplified cone extents 2.0 and 2.5 mm. Verify transitions, full seat, thread engagement, blind depth, locking and pullout independently.

## What could erase the saving

[Operations](stay-operations.csv) assume a qualified shop. Budget one 30-minute program for the common pattern and 30 minutes for fixture and datum setup. Each copy allows four machine minutes per end for facing and threaded features, five minutes for the two transverse stations and two minutes for indexing. Add three minutes for saw handling and deburring plus six for inspection per part. Charge 100% attendance. Divide repeated time only by 0.90 yield. Require matched length, end squareness, thread gauges, position, surface and loaded restraint checks. Dedicated fixtures, rework, proof testing and engineering are unpriced.

The 1.611 occupied hours and 2.778 paid hours overlap. Internal rates are $45 per machine hour plus $38.1375 per labor hour. The [external comparison](https://www.iit.edu/machine-shop/about) substitutes $85 per programming hour and $75 per nonoverlapping shop hour. At 80% yield, internal savings fall to $158.08. Doubling both setups alone leaves $112.17.

- At the $8.48 screw allowance, the **four-part processing ceiling** is $351.24 internally or $487.82 externally. With modeled processing, the **total eight-screw ceiling** is $181.28 or $282.97. Each threshold assumes the other estimate holds. Added fixture, shipping, qualification and integration charges consume the same margin.
- If the existing 4 in square [NOX lot](https://noxmetals.com/products/6061-t6511-flat-bar-4x4x12-inch) can be shortened before purchase, 418.8502 mm reserved plus 6 mm cleanup fits 18 in. The $143.21 lot replaces $192.76 for 24 in. Count the $49.55 difference only once. Revised partials would be $8,197.74 and $9,530.62. Recheck the whole cut plan if anything else changes.
- The [initial straight tool sweep](../results/fit.csv) shows blocked insertion paths in some stages, including the crown and underside caps. Review [staged access and separate gauges](../access.py) with the proposed service sequence and independent support before pricing final assembly. The amounts exclude those remedies and all [baseline holds](README.md). No supplier quote, procurement, fabrication or physical tests.

Run `python3 -B process.py` and `python3 -B parked.py` from this folder. The latter checks the installed IDs, bounds, quantities, cost bridge and byte reproduction of the three extension tables. Only `python3 -B parked.py --write` regenerates those tables.
