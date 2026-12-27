# Reproduce the digital evidence

Run from this study's root directory with Python 3.10 or later and assertions enabled.

```sh
python3 -B report/check.py
```

The runner verifies input SHA-256 values in [scope.csv](../scope.csv) and compares seven offline reports line by line. It does not fetch anything, load CAD or control hardware. Read [the decision](../README.md) first.

* [Energy](energy62.txt) recomputes reserve, timing and sag from EE60's aggregate L37 data. [Interface checks](fits62.txt) include the distinct inherited element-loss point.
* [Upper loads](loads62.txt) uses G59 changes, S57 first moments and the new metal ledger. It independently resolves a removed front arm-side corner and the directional sweep. [Cross-checks](choices62.txt) includes the signed ledger, commercial envelopes, energy sensitivities, opening stresses and travel counts. All model labels matter.
* [Grip](grip62.txt) evaluates a combined disturbance at an edge. [Yaw](yaw62.txt) integrates a time-varying torque model. [Capture](capture62.txt) audits C38's rigid mesh draw intervals, access conditions, slice aggregates and staged S57 sequence. Bounds apply only to the stated surrogate or mesh set.

## Independent native checks outside the portable set

The four optional CAD replays require the original exact study archives, extracted separately by their maintainer, and CadQuery 2.7 with compatible Open Cascade. They do not require the electrical replay context. The 2317-body D200 and 2001-body M56 ZIP hashes are checked in the script. Supply actual artifact directories through the indicated environment variables. Native BREP ordering and named gauges are mandatory. Only the scripts and observation logs are included here.

```sh
python3 -B report/bay62.py "$S56_OUT" "$EE60_DIRECTORY"
python3 -B report/assembly62.py "$S57_DIRECTORY"
python3 -B report/seat62.py "$S57_DIRECTORY"
python3 -B report/cowl62.py "$S57_DIRECTORY" "$L38_DIRECTORY"
```

Use the original S56 studies/s56/out directory, EE60 hardware/electrical/ee60, S57 studies/s57 and L38 study root. Compare [STEP readback](assembly62.txt), [carrier](bay62.txt), [receiver](seat62.txt) and [collar](cowl62.txt). Floating-point volume noise and CAD kernel differences may affect the last digits. Nominal seat overlap, straight removal paths and rigid body challenges cannot establish tolerance, endurance, load sharing or safety.

[Source hashes](../sources.csv) identify the four terminal archives. Other-revision costs, raw OEM files, native solids, fixtures, machine data and unselected rows are intentionally excluded. Empty exact_copy in the manifest denotes omission. Incoming counts do not mean every source result has been independently verified. The project continues to use its MIT license for original work. External manufacturer references remain subject to their own terms.


The 40 cylinder records at eight collar button stations in L38 access38.csv match [the R61 file](https://github.com/tysonalcorn/SPARK-1/blob/d37df43f4039efd99333116eba7f10744de0c863/studies/r61/L37/axis37.csv) exactly. Their digest is checked in the optional collar run. This file is not duplicated here. The native run separately reconstructs the 40 tool cylinders from actual installed button locations. The counterexamples are additional tests on the actual C38 part profiles. A repeated table cannot establish independent clearance at different geometry.
