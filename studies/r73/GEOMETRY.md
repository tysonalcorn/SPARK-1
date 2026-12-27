# R73 · Local geometry and replay guide

**Inspection only.** These eleven original STEP views contain 182 solid occurrences across alternatives, subassemblies and test shapes in millimeters. They do not form a complete assembly. Do not treat the gauges as installed components or the views as manufacture drawings. See the [decision and limits](README.md).

| View | Solids | Scope and local replay |
|---|---:|---|
| [Split corner](G72/studies/g72/results/corner.step) | 45 | Right-front location. [Check the keeper, pins and tools](report/seat73.py). The simplified wheel unit gives no vendor fit or safety assurance. |
| [Uncut angles](G72/studies/g72/results/joined.step) | 4 | Only the alternative angle at each station. Compare the right-front plate in place of both split ears. [Locating clearance](report/locate73.py). |
| [Cuff](S68/studies/s68/cuff/exchange/cuff.step) | 6 | [Panel and two screw envelopes](report/cuff73.py) local to the forearm. Excludes complete host movement. |
| [Long pads A](S68/studies/s68/exchange/face26.step) | 11 | Cable comparison at 26 mm jaw gap. [Interference screen](report/tip73.py). |
| [Short pads B](S68/studies/s68/exchange/edge26.step) | 11 | Alternative at the same gap. Tangency alone produces no modeled squeeze. |
| [Short pads B at tray](S68/studies/s68/exchange/edge24.step) | 11 | 24 mm opening at the tray sample. [Registration check](report/nest73.py). |
| [Tray gauge](S68/studies/s68/exchange/coupon.step) | 2 | Local ring and target. No rated tray, restraint or load. |
| [Assist dock](EE73/hardware/electrical/ee73/dock.step) | 36 | [Rigid withdrawal and side slip](report/dock73.py). The case boxes represent dimensions only. |
| [Socket gauges](EE73/hardware/electrical/ee73/dock_tools.step) | 4 | Compare the four tip planes with the nut faces. No grip or applied torque. |
| [Stationary interface](L50/studies/l50/park50.step) | 19 | [Six columns and local retention](report/columns73.py). Inspect hole spacing and missing mating features. |
| [Head catch](L50/studies/l50/catch50.step) | 33 | [Local tilt and service witnesses](report/catch73.py). The catch is a shared study. This subset omits both complete head variants and the host. |

## Offline verification

From this directory with assertions enabled, run one of the following.

```sh
python3 -B report/check.py
python3 -B report/check.py --sill --native
```

The first command uses Python's standard library and checks twelve reports. Adding `--sill` runs the independent contact solver with SciPy and NumPy. Adding `--native` also reimports the STEP views with CadQuery in eight geometry scripts. The full run checks 21 reports. Reference environment uses Python 3.12, CadQuery 2.7.0, cadquery-ocp 7.8.1.1.post1, SciPy 1.17 and NumPy 2.3.5. Results are compared line by line after the precision shown in each script. Different kernels or solvers can shift a boundary. Inspect any discrepancy before relying on it.

Before running, the checker verifies all 60 copied inputs against their exact byte counts and SHA-256 in [scope.csv](scope.csv). Study folders preserve the relative paths within their source sets. A blank copy field means the source member was omitted. The four source archive digests are [recorded separately](sources.csv). These original local calculations use the selected files directly. They require no network, protected replay context, hardware or private host assemblies.

A reproduced count means only that the stated model or dataset was reproduced. Full-vehicle fit and sight classifications recorded by the originating design studies are identified separately from local geometry checks. The tests cannot validate actual material strength, tire behavior, fail-safe logic, battery protection, a surveyed route or safe operation.
