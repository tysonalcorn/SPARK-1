# What a corner actually costs

No complete qualified corner can be priced. The following comparison separates cash outlay, one-off tooling, local hardware and shared power. Dollar figures are USD. Keep GBP and EUR separate. No zero prices for missing items.

| Path | First whole-stock mechanical outlay | Included shop and consumables per corner | Mechanical rows still unpriced | Four whole-stock mechanical outlay |
|---|---:|---:|---:|---:|
| S60-U | 640.62–811.62 | 95–240 | 9 | 2,137.74–2,821.74 |
| S60-B | 1,306.83–2,110.83 + €87.99 | 472–1,250 | 19 | 4,190.83–7,406.83 + €351.96 |
| G62 K | 1,093.37–1,534.37 + £264.16 | 275–690 | 17 | 3,742.25–5,506.25 + £1,056.64 |
| G62 HG | 1,312.95–2,253.45 + £264.16 + €143.99 | 589.50–1,530 | 22 | 4,170.93–7,932.93 + £1,056.64 + €575.96 |

[Station rows](../S60/studies/s60/out/one_corner.csv) · [G62 rows](../G62/studies/g62/results/corner_cost.csv) · [bus quantities](../EE64/hardware/electrical/ee64/tables/electrical_BOM.csv) · [replay](cost65.txt).

* U carries an integrated wheel, bearings and control proxy at $401–427, $141.58 for a first angle, $3.04 in reference fasteners and the machining allowance. Confirm braked suffix and interface before using that price. The CNY reference is an alternative. B adds two 6204 bearings, road wheel, stock for the spindle and plates, hardware, keyway and fitting work. The BFK557, several fitted parts and independent protection remain open.
* G62 HG includes motor and driver, two 6205 bearings, shaft, housing and machining estimates but still needs real coupling retention. Both G62 routes carry two 6800 bearings at $101.59 each, steel plate stock and the BFK458 reference. Do not repeat wheel, bearing or controller prices across alternatives. The G62 K angle allocation consumes 424 of 864 mm. One full stock purchase adds **$72.10** over four consumed shares. Deduct that only if reusable stock is demonstrably available. EE64's category columns omit $80.84 of K short-label references and $7.64 HG analogs. Its totals already include them.
* The [Nachi 6800 ZZE](https://apollousa.com/products/nachi-6800-zze-deep-groove-ball-bearing-10-mm-id-19-mm-od-5-mm-width) sensitivity would save $719.60 across eight bearings on the roller layouts alone. Shaft support centers at 200.7 and 251.5 mm relative to the 237 mm load line put 71.46% on the nearer bearing. Even without impact, 4 N·m at 12 mm and grip 0.20 entails about 1,215 N on that bearing versus [985 N static](https://www.nachiamerica.com/download/368-deep-groove-ball-bearings/#page=7). That grip would also require a normal load far above the proposed preload. No substitution or savings credit.
* EE64's 12 shared price rows total $3,330.68 including one pack pair. K adds $98.80, HG adds $683.78. U and B use the K total as a comparison only. Re-rate the actual brake supply separately. Count shared conversion and protection once. Exclude the alternate bus, superseded passive stations and old total BOMs. Thirteen open electrical classes overlap several mechanical classes.

## Scope completion sensitivity

[Residual allowance register](residual65.csv) assigns local hardware, retention and a common tooling and safeguard allowance. Planning uses midpoints for inherited ranges and stated planning allowances. The register includes a **placeholder** for each otherwise entirely unpriced BFK557, plus fitted parts, with no supplier equivalence. Do not substitute it for the functional design. Each row below is a mutually exclusive scenario. The first numeric column excludes the shared bill. The last uses four units with shared stock purchased once.

| Scenario | First with local allowances, USD low / planning / high | Shared electrical and program allowances once | Four with shared, USD low / planning / high |
|---|---:|---:|---:|
| U, incomplete safety baseline | 771 / 991 / 1,352 | 3,989 / 4,909 / 6,509 | 6,647 / 8,449 / 11,491 |
| B | 1,677 / 2,424 / 3,501 | 3,989 / 4,909 / 6,509 | 9,660 / 13,568 / 19,476 |
| K roller | 1,253 / 1,679 / 2,274 | 3,989 / 4,909 / 6,509 | 8,372 / 10,994 / 14,976 |
| HG roller | 1,473 / 2,148 / 2,993 | 4,574 / 5,494 / 7,094 | 9,385 / 13,006 / 17,987 |

Add the same original GBP and EUR amounts above. These scenarios still exclude chassis rails, full pack restraint redesign, independent motion authority, arm, head, survey, compute, body, proof testing, freight, taxes and any redesign needed to qualify. Never infer an all-in vehicle total. Each extra hour of shop work per station at the assumed $90/h adds $360 across four. Standard bearings and a combined hub could reduce sourcing effort, but a load-rated support and brake interface and the required machining remain the main design dependencies.
