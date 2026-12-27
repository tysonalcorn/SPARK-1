# R76 · Local geometry and reproducibility

**Digital comparison only.** Dimensions are in millimeters. Several views depict the same components or interchangeable gauges. The assembly, tools and electrical package have no physical approval. No external host connection or motion is authorized.

| Open a diagnostic file | Solids | Scope |
|---|---:|---|
| [G76 window profiles](G76/studies/g76/out/window.step) | 4 | Alternative receiver windows with rounded corners. S71-B retains the earlier profile. |
| [D71 connector bay STEP](S71/studies/s71/exchange/D71.step) and [native BREP](S71/studies/s71/exchange/D71.brep) | 17 each | One local set, including 12 fastener envelopes. The two formats represent the same parts. |
| [EE76 lead comparison](EE76/hardware/electrical/ee76/loom76.step) | 42 | New local shapes only. The comparison shifts the control housings 14.05 mm down and uses separate existing head-side geometry absent from this extract. |
| [Pull and reaction gauges](EE76/hardware/electrical/ee76/pull76.step) | 7 | Closed-hatch negative control. |
| [Shoulder gauges](EE76/hardware/electrical/ee76/shoulders.step) | 2 | Alternative to the earlier open forks. Only a local contact check. |
| [Witness panel and box](EE76/hardware/electrical/ee76/desk.step) | 40 | External desk geometry. The enclosure is a generic fit proxy. |
| [Desk tools](EE76/hardware/electrical/ee76/desk_tools.step) and [approach gauges](EE76/hardware/electrical/ee76/approach.step) | 14 and 18 | Controller access gauges. All circuits are disconnected. |
| [L53 local optics BREP](L53/studies/l53/optics53.brep) and [order](L53/studies/l53/optics53.csv) | 228 | Stationary camera, shutter, LED and two-axis gaze diagnostic. Whole-head yaw and host support remain outside the model. |
| [L53 pivot gauges](L53/studies/l53/pivot53.step) | 8 | Subset of those same parts in neutral position. See [diameter checks](report/pivot76.txt). |

## Replay

Run these offline commands in this study directory. Use Python 3.12 with assertions enabled. The first command checks every selected input hash and runs the table and arithmetic checks. The second includes the native geometry checks using CadQuery 2.7.0 and its Open CASCADE dependencies.

```sh
python3 -B report/check.py
OPENBLAS_NUM_THREADS=1 python3 -B report/check.py --loads --native
```

Each job compares its output with its matching text file under report. The [origin index](sources.csv) records the original archive identities. The [exact selection](scope.csv) records member lengths and SHA-256 hashes. Independent checks and documentation are separate from the frozen inputs. An inherited count, price or recorded collision is a source assertion unless a replay recalculates it.

## Scope of the geometry

* [Receiver test](report/window76.py) compares the four surfaces with a local rectangular neck approximation. For the optional direct comparison use the two matching files installed.csv and installed.brep from the [R75 public wheel subset](https://github.com/tysonalcorn/SPARK-1/tree/5176f07fc07155eda017f187a6bbb75f667203f1/studies/r75/G74/studies/g74/results). With that directory as the second argument to `python3 -B report/window76.py G76/studies/g76/out`, the check validates both hashes before comparing 112 modeled overlaps.
* [D71 readback](report/d71.py) compares the local solids in two formats and tests shifts of nut pockets and hatch alignment. [Loom check](report/loom76.py) intersects the EE76 shapes with these local parts. A 0.10 mm air gap at the centered cable guide provides no demonstrated grip. Rigid displacement by 0.11 mm causes contact.
* [Desk comparison](report/desk76.py) includes static tools, blockers and a straight rear socket challenge. Contact with a normal finger gauge cannot establish lockout or safe interlocking.
* The full integrated host, electronics, cables under load, fixtures, physical tolerances and moving vehicle are outside these CAD extracts. The [revised order](S71/studies/s71/out/sequence.csv) and [pair records](S71/studies/s71/out/joints.csv) are digital interface evidence. No independent whole-assembly readback is claimed.
