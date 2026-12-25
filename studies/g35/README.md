# SPARK-1 · One battery on board

**G35 · Mechanical alternatives and procurement review.** The parked S30 assembly stays unchanged. Neither branch authorizes fabrication, charging, service or travel. S33 is a separate engineering study.

## Which configuration deserves a mock-up?

| Comparison | One pack in the robot | Total precharged inventory and one external charger | Consequence |
|---|---:|---:|---|
| One continuous outing | 1,440 Wh, 9.2 kg pack | $889.98 | No exchange. Only 16 of 48 illustrative loaded cases clear the delayed energy budget. A protected bay, lead path and usable rolling power remain open. |
| Operator-assisted exchange | 720 Wh, 4.5 kg pack | Two packs for $869.97 | The regular three-floor timing model clears reserve with one staffed exchange. Even the best delayed two-leg split misses reserve in every revised mass case. |
| Operator-assisted exchange | 720 Wh, 4.5 kg pack | Three packs for $1,289.96 | One charged cassette per floor clears the two-revisit-per-floor scenario. Concentrating all six revisits on one upper floor can exhaust reserve. |

Prices are comparison snapshots for packs and one charger only. They exclude cases, transfer equipment, protection, freight and tax. Charger pairing is unresolved. Keep the uninterrupted survey goal open. A removable cartridge gives a practical, separately testable alternative where an operator can meet the robot safely. No connected spare, automatic transfer, pack modification, hot swap or parallel operation is proposed.

[Three cassette inspection views](results/cassette.zip) · [Fixed bay and front shield](results/inspection.zip) · [Mechanical checks](mechanical.md) · [Load and energy cases](results/mission.csv) · [Original studies and replay](replay.md)

## What changed

* The [narrow S30 comparison](results/narrow.csv) preserves 4 mm clearance for the body and 2 mm for its service wing under the 2 mm growth case over 500 mm travel. It uses the thin side across the robot. The new cartridge uses the broad face down per the manufacturer's listed height. Its wider floor intersects the original tabs. Both orientations require supplier confirmation.
* The lower access shield steps forward 60 mm and the four screw stations move outward 16 mm per side. Rerouted metal tabs let the supported carrier cross between them. The original width and full-body front extent remain bounded by the arm and tray. The raised access cover changes the local appearance and needs industrial-design review.
* The [supported transfer study](results/transfer.csv) adds a cross-locked draw pin separate from the running stops. It tests the slide past the actual guards, arches and gates in stages. A bare shaft through aligned holes would be free to drift. The new pin has a head and transverse M3 keeper with a modeled locking nut. The seat, tooling and unsupported fault cases are described in the [mechanical review](mechanical.md).
* A working cold exchange still needs independently rated restraint, positive mechanical docking, insulated disconnected parking, validated terminations, feedback and safe recovery. One missing guide already invalidates two modeled states. Loss of the external bed invalidates 777. These are engineering risks for a workshop fixture. No weight should be carried by a connector, a printed cover, a person holding the module or the robot's motors.

## Why the register has so many unpriced rows

The 508 unpriced vehicle records include 248 review items, 120 fabrication rows, 38 print candidate rows, 93 buy rows and nine mixed buy/fabricate rows. Some are details of an existing purchase. Others lack a compatible grade, drawing or supplier. Counting all of them as orders inflates the budget.

| Detail | How to use it |
|---|---|
| [All 591 Vehicle IDs](rollup/tables/disposition.csv) and [work packages](rollup/tables/families.csv) | Follow each ID through its source and ownership. The 1,931 Vehicle occurrences and 102 separately scoped occurrences reconcile to all 2,033. A factory lead or repeated drawing record never adds another pack. Total extrusion length remains 1,944 mm. |
| [Print and stock review](rollup/README.md) | 58 families account for 62 meshes including records outside the print category. At 90% yield the historical meshes require nine color-separated 1 kg spools, estimated $197.91 plus $5.30 electricity. Re-slice any changed shield before revising the total. |
| [Fabrication comparison](rollup/tables/operation-cost.csv) | Seven S30 operations use 1,409 minutes, $1,761.25–3,522.50 of illustrative shop labor. This is a subset of any broader allowance. Do not add it again or carry superseded S30 machining into the S33 option. |
| [Fastener review](pricing/README.md) | 56 source IDs, 25 priced comparison purchases covering 39 rows and three conditional pack reuses. The full $50.86 is outside the subtotal. Twenty-nine screw rows need a larger head allowance. |
| [Optional replacements](pricing/nut-price-replacements.csv) | The four alternative nut prices cover 30 units for $2.10. Replace by existing ID only after approval. This would take 508 unpriced lines to 504 and the partial vehicle figure to $5,664.76. Never append them or add them to another hardware quote. |
| [New alternatives](increment.csv) and [operation allowances](results/allowances.csv) | Keep separate from all S30 orders. Select the shared face once and only one internal architecture. Multiply cassette-specific quantities by actual precharged inventory, not by CAD appearances. |

The current official [BOM](../../BOM.csv) remains authoritative. This review has no complete vehicle total. Keep any independent purchasing roll-up separate, with one installed pack, stock length counted once, confirmed pack yields and all excluded scopes intact.
