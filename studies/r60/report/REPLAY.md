# How to reproduce R60

From studies/r60 run `python3 -B report/check.py` with Python 3.11 or later, assertions enabled. It checks every included original input against [scope.csv](../scope.csv) and compares eleven deterministic numerical or table replays with the corresponding text files. It requires only the standard library. Printed pass messages indicate reproduction, with no change to the physical hold. CSV column counts describe model cases and are never test repetitions or probabilities.

| Script | Scope |
|---|---|
| reaction60 | Balance, contact complementarity and exact cylinder check for the critical G57B single-loss point. The supplied clearances at other poses are tabulated values. |
| tire60 | Missing-fastener load, terrain pitch, limiting plane after multiple loss and fit corrections. |
| brake60, rf60 | S55 longitudinal equilibrium and G57B replacement torque. Signed reactions and fault sets remain separate. |
| route60 | All S55 projected vehicle bounds and heading candidates, separate leading/trailing pose pairing, and reclassification of G57B route rows. |
| tilt60 | EE58 support and clearance arithmetic at transfer. |
| energy60 | EE58 continuous reserve and guard, 253 contiguous three-leg partitions and per-rail added power sensitivity. |
| service60 | Handle and tool staging counts, geometric work and flexure screens. |
| mass60 | Alternative mass and cost ledgers, cover access, grouped CAD checks. |
| head60, yaw60 | A36 loss boundary and finite torque ramp, B36 mass change, ideal stopping and the separate weak-voltage example. Numeric mode reports recorded geometry witnesses. |

Use [sources.csv](../sources.csv) to identify the four exact source archives. Only selected original text is included. All four archives remain separate from this delta. A field in [scope.csv](../scope.csv) identifies matching prior public paths. [R59](https://github.com/tysonalcorn/SPARK-1/tree/f70cf117173645df56f1a0c47c088b43677154cb/studies/r59) is the predecessor. Its L35 pulse35 table supplies the overlap and run cases for the weak 41.40565109 V intercept example. This fixed intercept differs from the changing EE58 state of charge.

[Single loss excerpt](single60.csv) is the unchanged header and 384 rows of G57 studies/g57/results/loss.csv in source order. Select scene EE58_plus2 and faults LF RF LB RB. Original full SHA-256 `19046dc3db2a0171946f24a56895cce3b3596efb786de02d0933bd1df53fca9d`. Keep the original line endings. Checksum coverage for the excerpt is in the branch inventory.

## Additional checks with the separately held original geometry

No geometry is required for check.py. To independently repeat the solid checks, use CadQuery 2.7 and the exact archive roots specified in the manifest. Define L as the extracted L36 root, G as the G57 studies/g57 directory, S as the S55 studies/s55/out directory, and E as the EE58 hardware/electrical/ee58/tables directory. These commands are offline and take no hardware actions.

```sh
python3 -B report/tilt60.py "$E" --cad
python3 -B report/tire60cad.py "$G" --full
python3 -B report/shoe60.py "$S"
python3 -B report/head60.py "$L" "$L"
python3 -B report/cap60.py "$L"
```

The tire log without --full covers the local station and relief. Full replay also checks the complete G57B seats and rear sweep. The pack CAD run adds 30 solid checks to the numerical log. The S55 run reads S55.zip, body.csv and losses.csv. The first head run checks A36 and the second tests B36. Small rounding differences near contact may depend on the geometry kernel. Challenge displacements after first intersection are penetration witnesses, never feasible positions. No part, site, battery, brake, stop or motion has been physically qualified.
