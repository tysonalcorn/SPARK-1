# SPARK-1 · Socially Perceptive All-Purpose Robot Kit

**Digital studies only. [S30](../README.md) stays parked. S31 was rejected for installation.** No build, printing, power, lifting, charging, movement, field use or purchasing release. Nothing here implements autonomous control. The [earlier R31 research branch](https://github.com/tysonalcorn/SPARK-1/tree/research/r31-reviewed-studies) preserves the preceding study decisions.

The long-term benchmark is an authorized multi-floor survey. The operator defines scope, controls consent and can stop the robot. Future autonomy would plan, capture, check coverage and report missed or inaccessible rooms. Ordinary elevators and unlocked doors must remain available to others and close and latch normally. No access bypass, wedging, obstructing egress or emergency controls. Export requires separate operator approval.

## Decisions

| Study | What the model shows | What remains blocked |
|---|---|---|
| [G34 door and ordinary control geometry](g34/README.md) | Keep the tray. Removing it delays first interference from about 6.51° to 9.64°. A fixed heading needs at least 112.31 mm across the rectangular lever face versus 38 mm at the fingers. This bound excludes the perpendicular return. | No demonstrated door passage, moving contact or safe elevator transfer. |
| [G35 cold cassette](g35/README.md) | One loaded cassette weighs 5.905 kg including a 4.5 kg pack. Spare packs stay offboard. | A staffed cold exchange interrupts autonomy. Support loss can drop the cassette. No hot swaps. |
| [L10-F fixed survey sensors and neck](../hardware/head/h48/l10/README.md) | Two scanners and a forward depth gauge improve visibility. The 350 mm circle clears the unobstructed sample. Tall cargo still hides 22 of 360 directions at 1 m. | Optical calibration, load restrictions, privacy shutters, neck restraint, power and coverage all need qualification. |
| [S34 seated interface](s34/README.md) | 2,066 registered solids, including only the sensor changes. Nominal fit masks a pilot interference at 0.081 mm lateral offset. | Keep service locked. Require positive guidance and an independent anti-drop path. |
| [Corrected EE34 energy and electrical comparison](../hardware/electrical/survey34/README.md) | Two regular starts or three scheduled delayed starts fit the energy allowance in 48 of 48 modeled cases. Adding 30 minutes and approved export fails all 48 delayed cases. | Every revised rolling case exceeds the electrical allocation. Charger documents conflict. No live or unattended exchange. |

For energy decisions use [EE34 integrated comparisons](../hardware/electrical/survey34/comparison.csv). Its later mass and auxiliary assumptions give the fixed 1,440 Wh option zero delayed passes in 48 cases, superseding G35's 16. Counts describe sensitivity scenarios and cannot predict reliability. Continuous unattended endurance remains open.

## Scope, provenance and costs

The [parked register](../BOM.csv), [order groups](../procurement/orders.csv) and [cost rules](../docs/bom.md) remain authoritative. Separate alternates, component ledgers, shop scenarios, protected reserves and historical comparisons overlap. **Do not sum them into vehicle cost.** Of EE34's $309.44 conditional comparison, $259.51 is already in the comparison scope. The L10-F notes separate $68.2804 of historical allowances before pooling two controller purchases. The allocation correction leaves the group total unchanged.

All added text, scripts, CAD, mesh candidates, illustrations, tables and gauge models are original project material under the [MIT license](../LICENSE). Manufacturer dimensions, prices and ratings are inputs cited in each study. No supplier CAD, manuals, proprietary profiles, embedded product photographs or third-party libraries are supplied. [Notices](../THIRD_PARTY_NOTICES.md) and the [combined file inventory](../FILES.csv) apply.

The [L8](../hardware/head/h48/l8/README.md) files match R31. The [L9](../hardware/head/h48/l9/README.md) dependency includes the six inventory and ledger updates supplied with L10-F. Both are historical studies. The [S33 frame](s33/README.md) and [EE32 cassette table](../hardware/electrical/distribution32/cassette.csv) are inputs only. S32 is outside this selection. Its optional stand comparisons require separate inputs. For price scripts pinned to the earlier 712-row register use a separate checkout of the [original public register](https://github.com/tysonalcorn/SPARK-1/tree/052ccde2dabebbf69c476d5685eb94139a7decd2). Never replace the root register to satisfy a historical digest.

## Offline review

Run from a disposable checkout root with assertions enabled, Python 3.11+, NumPy and CadQuery 2.7.0. Geometry comparisons can depend on kernel version. Keep outputs external. These checks read stored studies or rerun selected digital comparisons.

```sh
set -e
python3 -B tools/bom.py
python3 -B tools/check.py
python3 -B studies/g34/verify.py
python3 -B studies/g35/verify.py
python3 -B hardware/head/h48/l9/audit.py
python3 -B hardware/head/h48/l10/audit.py
python3 -B studies/s34/registered.py
OUT="$(mktemp -d)"
python3 -B studies/replay_inputs.py "$OUT/inputs"
S33=studies/s33/results
ORDERS=procurement
G35="$OUT/inputs/G35-reviewed.zip"
L10="$OUT/inputs/SPARK-1-L10-F-candidate.zip"
```

Continue in the same shell with [EE34 replay](../hardware/electrical/survey34/verify.md). The [archive helper](replay_inputs.py) rebuilds the exact pre-correction ZIP inputs used by the electrical study and refuses a digest mismatch. This includes the old cost wording inside the temporary input only. Use the [corrected classification](../hardware/head/h48/l10/costbuy/README.md) here. Do not reuse those temporary archives as current procurement data.
