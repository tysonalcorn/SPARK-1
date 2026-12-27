# R74 digital inspection files

**Stationary and offline only.** These original solids are local fit studies in millimeters. They include gauges, repeated parts and alternative positions. Adding all their occurrences gives no vehicle count. Use the [review](README.md) for the governing access, support, privacy, energy and mobility limitations.

| Local view | Solids | Scope |
|---|---:|---|
| [Wheel stations](G73/studies/g73/basis/station.brep) | 174 | Open CASCADE BREP with modeled wheel envelopes, covers, ties and spacers. No commercial motor drawing or certified attachment. |
| [Four angles](S69/studies/s69/mount/angles.step) | 4 | Compare directly against the wheel stations. These four parts repeat there. |
| [Indexed tool](S69/studies/s69/exchange/carrier.step) | 26 | Carrier with the smaller bore sample. No gripper load qualification. |
| [7.2 mm](S69/studies/s69/exchange/article72.step) and [7.6 mm](S69/studies/s69/exchange/article76.step) | 1 each | Alternative digital fit samples. |
| [Computer Assist carrier](EE74/hardware/electrical/ee74/module.step) | 32 | Dry mechanical clearance comparison. No live connector or functional electrical claim. |
| [R39 lead](EE74/hardware/electrical/ee74/rightangle.step) | 4 | Swept cable and connector, latch and withdrawal reservations. |
| [F51 lower interface](L51/studies/l51/module51.step) | 15 | Shoulder, receiver, ties, roof, rails and termination gauges. The control boot conflicts with the alternate elbow. |

All eight files are exact copies of project-created geometry. The [selection index](scope.csv) maps each retained member to the [frozen source digests](sources.csv). The tables include values for tests outside the geometry selection. A table check confirms the stated sample coverage or arithmetic only. No full host, fixture, supplier CAD, manual, print instructions, host software, images or embedded archives are provided. Where licensed third-party products are compared, only public factual specifications and references are used.

## Offline verification

From this directory, with assertions enabled, run

```sh
python3 -B report/check.py
OPENBLAS_NUM_THREADS=1 python3 -B report/check.py --sill --native
```

The first command verifies all input digests and runs twelve standard library checks. The second adds one independent contact solver and eight local CAD checks, for 21 reports. The tested environment uses Python 3.12, NumPy 2.3.5, SciPy 1.17, CadQuery 2.7.0 and cadquery-ocp 7.8.1.1.post1. The checks compare printed results with the recorded study outputs at the shown precision. For other kernel and solver versions, investigate any variation near a boundary. Run no scripts with optimization enabled.

The scripts read local files and perform digital calculations. Native comparisons use Open CASCADE booleans and distances. They examine only the bodies and cases named in each script. The driver study uses the six final installation box reservations in S69 with its recorded monitor offsets. The cable check imports both final local STEP files directly. The broader full-body findings are reported separately. None of these files authorizes a lift, actuation, charging, host connection, capture, fabrication or purchase.
