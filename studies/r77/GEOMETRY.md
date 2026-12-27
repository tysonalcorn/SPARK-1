# R77 geometry and calculation checks

The [review](README.md) concerns an unpowered dimensional study. **No drawing, tool path or numerical result authorizes construction or service.** All geometry is in millimetres. Calculations require Python 3.11 or later with assertions enabled. Use the following commands from this directory. No script needs a network or equipment connection.

```sh
python3 -B report/check.py
python3 -B report/check.py --native
```

The first command verifies the byte length and SHA-256 of the selected [source members](scope.csv), runs independent calculations and checks each stdout line against a committed transcript. The second adds local CAD comparison using CadQuery 2.7.0 with OCP 7.8.1.1. Kernel revisions may change numerical or serialization results. The scripts do not reconstruct a full vehicle. The original [archive ledger](sources.csv) records the identity and selection count for each contributing study.

## Screw and rail

[contact54.brep](report/contact54.brep) contains only two unchanged project solids in their original positions. It is a new diagnostic export. The standalone L54 input named in the archive ledger contains studies/l54/upper53.zip (SHA-256 `faaa4802ba29218b70c010ebf8afb697bd53eedb74b3bfca9169b10bdec2c3b7`). In its order.txt and assembly.brep, one-based positions 544 and 576 are H12_M3_7_1 and rail51_-1. [origin54.py](report/origin54.py) optionally checks the two-solid serialization against that exact standalone input. The selected pair has SHA-256 `f64a45bfb18af1e9669cf96ff6da11140b5f06081d608ae5da4732dbcb97ff9a`. No standalone archive is needed for the test below.

[rail.py](report/rail.py) measures both volumes, locates the axis from the actual screw, translates the fastener, checks distance and intersection for 34 positions and compares 49 angled tool cylinders with the rail. Tangency alone gives no withdrawal margin. The [recorded interference](report/rail.txt) rejects the straight pull. No alternate angle, flexible deformation, retention or driver purchase is assumed.

## Optional comparison to the published lower frame

Obtain the raw [R75 lower-frame file](https://github.com/tysonalcorn/SPARK-1/blob/5176f07fc07155eda017f187a6bbb75f667203f1/studies/r75/G74/studies/g74/results/installed.brep) separately. Set R75_LOWER_BREP to the absolute local filename before running the third command.

```sh
python3 -B report/check.py --native --legacy
```

[lower.py](report/lower.py) checks SHA-256 `13379c043cd49d77d359cbf524b79c0bafc1cda33b48c45aa8143995ae6f2476` and validates 374 ordered volumes and bounding boxes before reuse. Sixteen head corridors, two radii and 176 earlier solids give 5,632 tested pairs. The 16 bolt and sleeve pairs are also challenged at 0.34 and 0.36 mm lateral shift. These early checks do not contain the table. The late obstruction comparison uses the archived intersection records and independently tests projected bounds and equivalent section thickness. Locations, bounding boxes, pressure limits and sampled clearances alone cannot certify complete access, structural load, lock retention or safe assembly.

## Detached trim

Three original, unchanged ASCII STEP members from S72 are included in [exchange](S72/studies/s72/exchange). Their intended colors describe the design. The neutral exchange files carry shape only. The original wheel-face construction uses concentric cylinders and four stepped recesses. [trim.py](report/trim.py) reimports each file, checks its expected analytic volume and the assembled sum, tests positive-volume intersection and probes each recess at four radii. It independently resolves misregistration and clearance from the 60 stored [sensitivity inputs](S72/studies/s72/out/coupon_stack.csv). Face contact is not retention. No print, process, installed wheel or service acceptance follows.

The [part ledger](S72/studies/s72/out/locate.csv) is an ID map only. Host and panel results are index, count, budget, tolerance and bounding calculations against recorded experiments. The [P1 error window](S72/studies/s72/skin/travel-window.csv) uses independent opposing face errors. For error t the travel must exceed 3.90 + 2t and stay below 4.57 − 2t. The public checks do not require or export a host assembly.
