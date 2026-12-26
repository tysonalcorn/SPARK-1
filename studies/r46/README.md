# R46 review replay

Read [HANDOFF.md](HANDOFF.md) first. These are offline review calculations. No machine commands, vendor files or input archives are shipped here. Keep all physical work on hold.

Use the five exact filenames and digests in [sources.csv](sources.csv) under a local `inputs` directory beside this file. The R45 archive is the reviewed delivery package, distinct from the payload-only ZIP. The four current study archives are independent inputs. [members.csv](members.csv) maps all their top-level members. Use a disposable copy with Python 3.12 and CadQuery 2.7.0 with its dependencies. Do not disable assertions. The scripts can overwrite local result tables.

```sh
python3 -B verify.py
python3 -B drive.py
python3 -B tabletop/check.py
python3 -B power/check.py
python3 -B neck/check.py
python3 -B overlay.py
python3 -B bay.py
python3 -B witness.py
python3 -B space.py
python3 -B limits.py
```

Compare printed output with the corresponding text records. Numerical noise near tangent faces depends on the kernel. Use volume, common IDs, interference witnesses and distance jointly. The overlay checks only new pairings, with positive intersections above 0.00001 mm³ after bounding-box pruning. It does not prove assembly order or clear the installed vehicle. Geometric growth allowances on battery boxes are illustrative. Pure forward translation uses the union of rectangular volumes over the entire 500 mm path. The hypothetical skin omission does not prove that fasteners or service tools are accessible or that the battery can be supported.

The base and additional actuator evidence is in [base.md](base.md). The independent [electrical](power/notes.md), [head](neck/README.md) and [fixture](tabletop/decision.md) notes identify scope-specific limits. All costs are comparison lines. Nothing changes canonical procurement.

The saved [receipt](remote.csv) records each queried GitHub file object ID at the pinned R45 commit. The connector requested the first line for efficiency, using base64 for binary responses. The offline check compares all 326 returned IDs against the reviewed inventory, then reconstructs the Git tree using regular file mode 100644. No network call is required for replay.
