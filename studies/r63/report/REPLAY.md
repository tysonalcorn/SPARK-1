# R63 replay

From this study directory, use Python 3.11 with assertions enabled and run `python3 -B report/check.py`. The runner hashes 44 selected CSV inputs and checks nine independent calculations against text outputs. It needs only the standard library. No hardware or network calls. Use the original decimal point and preserve unmodified line endings.

The [source register](../sources.csv) pins the five input archives. [Scope](../scope.csv) records which members are distributed. S58 names the terminal S58-R study, including its signed table reactions. The portal geometry, low battery transfer, historical motor keepouts and mesh checks require original design assets outside this text release. Their recorded observations and read-only scripts are included. The text replay does not regenerate those solids or qualify printability.

## Optional geometry controls

For a reviewer with access to the original project models, use these arguments in order. Each path is relative to its own unmodified study extraction. STEP and BREP checks need CadQuery and OCP. Different kernels can vary on tangent surfaces. Use positive shared volume and the reported cutoffs. Do not substitute a different assembly revision.

| Script under report | Arguments |
|---|---|
| cartridge63.py | S58 studies/s58/out |
| drivebox63.py | S58 studies/s58/out |
| mesh63.py | S58 studies/s58 |
| rack63.py | S58 studies/s58/out then EE62 hardware/electrical/ee62 |
| bay63.py | EE61 hardware/electrical/ee61 then the S57.zip and S55.zip native models in that order |
| mount63.py | The G57BE.zip native model from G58 |

The last two comparisons also require earlier native models. Their input digests are pinned inside the scripts. They cannot establish a transfer to S58-R. CAD, images, machine files, correspondence, private replay inputs and supplier assets are excluded. Product links in the review provide source context. A data sheet does not establish performance of a modified assembly.
