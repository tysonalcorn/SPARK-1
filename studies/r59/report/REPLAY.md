# Offline replay

From studies/r59 run `python3 -B report/check.py`. The check uses local CSVs and offline arithmetic only. Tested with Python 3, NumPy 2.3.5 and SciPy 1.17.0. Keep assertions enabled. It verifies selected source identities, then compares the eleven numerical logs including the 144 signed elevator rows. Tiny rounding or degenerate LP changes on another numerical stack may require inspecting the reported values. The route generator is also checked for row count, floor transitions and default unavailable status. Fill a private local copy only.

The source archive inventory is in [sources.csv](../sources.csv). [scope.csv](../scope.csv) gives each original outer member and SHA-256 and identifies retained text. Paths under earlier studies refer to those respective R54 through R58 research branches, not additional directories here. The G56 signed change table covers the beam/receiver, the EE57 fixture uses system.zip, and the later raised.zip is checked separately. The preserved S54 reference is the slider case. K adds the through receiver. These are different assemblies.

## Intentional exceptions

Archived comparisons requiring original non-redistributed inputs are identified below. Logs and scripts permit inspection without unreviewed geometry or vendor documents. The public numerical replay makes no fresh claim of reconstructing a CAD model or measuring a real object.

* `python3 -B report/transfer.py EE57/hardware/electrical/ee57` with the complete EE57 source, including installed57.step, withdrawn57.step, fixture57.step and their three matching tables. Compare transfer.txt.
* `python3 -B report/strike.py S54/studies/s54/out/S54.zip S54/studies/s54/out/S54-K.zip G56/studies/g56/results/system.zip G56/studies/g56/results/raised.zip` with the four complete assembly archives. Compare strike.txt. Both witnesses use CadQuery 2.7.0. They compare specific interference and support positions. They are not exhaustive assembly inspections.
* `python3 -B supplement/ind56.py SPARK-1-EE56-review.zip` requires the complete separately held EE56 archive and checks its pinned hash. Compare supplement/ind56.txt. The smaller vendor59.py replay needs only two selected EE56 tables.
* [overlap.csv](overlap.csv) records 33 input hashes checked against the exact studies at review time. Only hashes and relative published-safe suffixes are provided. No separate replay context, vendor data package or executable equipment interface is included.

Use the CSVs as bounded comparisons, never as a controller configuration, operating limit or approval.
