# Replay R65

From studies/r65 run `python3 -B report/check.py` with CPython 3.11 or newer and assertions enabled. The review has no network calls, controller interface, third-party runtime packages or actuation commands. It checks the included source member hashes and compares these nine offline results with the frozen text receipts.

| Script | Boundary |
|---|---|
| grip65 | G62 support, roller and brake-loss bounds |
| stop65 | S60 ground states and force allocation under contact loss |
| trade65 | Ideal inverse wheel torque bounds, no guarantee of torque after a fault |
| rise65 | Rigid signed transition and catch work |
| cost65 | Whole stock, non-additive cost alternatives, open items and allowances |
| yaw65 | Parked support delta, section and load extrema, step stopping and power |
| power65 | Independent supplies, dispatch, source resistance and hold-current alternatives |
| service65 | EE64 platen support, tool and swept box records |
| match65 | Variant interfaces, inventory, support after the mass change and split bed projections |

Three native replays require a separate CadQuery 2.7.0 environment and the **original exact study ZIPs**, which are deliberately absent from this text selection. From the report directory use `python3 -B native65.py G62_ZIP`, `python3 -B fixture65.py EE64_ZIP` and `python3 -B pan65.py S60_ZIP EE64_ZIP` with paths substituted. These scripts verify the original archive digests and read selected solids. Corresponding text receipts are included. They do not reproduce every geometry test from the disciplines. No receipt substitutes for measuring a physical assembly.

The optional full L42 table check uses the original L42 directory with `python3 -B yaw65.py L42_DIRECTORY G62_RESULTS S60_OUT`. It rechecks the signed extrema against space42 and the inherited inputs if present. The portable version embeds those four extracted values and identities without redistributing old tables. The L42 beam model and S60 crossing program were not independently solved. Their comparative extrema are bounded study evidence. Source filenames in the exclusion ledger only identify lineage. Original texts and programs are under MIT. Manufacturer references describe factual inputs, with no copied manuals or supplier geometry.

Numerical agreement is a reproducibility check. Keep the parked chassis, operating holds and all separate fault cases visible. No procedure here authorizes physical assembly, energized trials or field use.
