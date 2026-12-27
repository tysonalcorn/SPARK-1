# Reproduce the comparison

Use Python 3.10 or later with assertions enabled. In the study directory run the following without equipment connected.

```sh
python3 -B report/check.py
```

This is a standard-library, offline regression. It compares every selected original CSV to its exact SHA-256 and size in [the inventory](../scope.csv), then checks the captured outputs of eleven scripts. No files are downloaded. The equations and results are engineering comparisons, not verified characteristics of a built robot.

| Test | What the portable check covers |
|---|---|
| head61 | Earlier one-piece stock, gaze and guided withdrawal. The log includes recorded solid witnesses checked separately. |
| yaw61 | C37 revised stock, support reaction, ramp stopping by integrated step responses, ring sensitivity and electrical headroom. |
| fit61 | EE59 grid dimensions, reported cells and docking obstructions. |
| power61 | EE59 duty, module currents, share sensitivity and exhaustive 3 to 5 leg scheduling from preserved work vectors. |
| wheel61 | G58 wheel and shaft, axle reactions, friction bound and asymmetric spring-brake response. |
| stop61 | S56 through-spindle and reference support forces, controllable and imposed braking. |
| choice61 | Matched payload and deck, traction and RF brake requirements. |
| fixtures61 | C37 ten slicer summaries and gaze, outer dimensions, door allowance and pod gaps. |
| ledger61 | Shoulder inventory, vault credits, independent head debits and two optional upper overlays. |
| terrain61 | Both signed travel directions, minimum grip and wheel torque at 0.60 for the two landing models. |
| interface61 | M56 interference counts against the captured CAD log, D200 removal order and distinct price alternatives. |

## Additional CAD audit with the original files

The native inputs are outside this text selection. [Archive fingerprints](../sources.csv) identify the exact review sets. The reports include the independent geometry scripts and outputs, not a public reconstruction of the assemblies. The optional commands below use the separate original studies extracted with one top-level directory per study as shown. Use CadQuery 2.7 with its Open CASCADE and NumPy dependencies. The S55 input is the earlier R60 research host. No private replay inputs, machine code or supplier solids are needed. Parent directories must match the hashes specified in the scripts or evidence logs.

```sh
python3 -B report/box61cad.py S55/studies/s55/out/S55.zip
python3 -B report/fit61.py EE59/hardware/electrical/ee59/tables --cad S55/studies/s55/out/S55.zip
python3 -B report/wheel61.py G58/studies/g58 --cad
python3 -B report/pod61.py G58/studies/g58
python3 -B report/head61.py L37 L37
python3 -B report/neck61.py L37
python3 -B report/holder61.py S56/studies/s56/out
python3 -B report/mount61.py S56/studies/s56/out
python3 -B report/carrier61.py S56/studies/s56/out
python3 -B report/reinstate61.py S56/studies/s56/out
python3 -B report/ledger61.py S56/studies/s56/out L37 S56/studies/s56/in/out-swaps.csv
```

Use the matching text filenames for comparison, except [fit61cad](fit61cad.txt) for the fit command. The wheel log appends CAD-only lines. In the optional head command, pinned solid test assertions execute after printing the recorded cases. Numerical kernels may report different insignificant digits or vertex order. Mechanical handoffs and shaft reactions are still unqualified. The optional power61 argument is the archived [EE58 duty vector table](https://github.com/tysonalcorn/SPARK-1/blob/192e1ec2c2fda8711138abf17a6a5d2673b2a43b/studies/r60/EE58/hardware/electrical/ee58/tables/event.csv). The [S55 swap delta](https://github.com/tysonalcorn/SPARK-1/blob/192e1ec2c2fda8711138abf17a6a5d2673b2a43b/studies/r60/S55/studies/s55/out/swaps.csv) is represented once in ledger61.

Keep the distinctions between positive clearance, no positive intersection, missing evidence and an actual failed constraint. A static box study cannot establish clearance under motion, control authority, impact containment, user acceptance or any physical capability.

