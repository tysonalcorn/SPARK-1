# Replaying the G36 review

This is an optional design study. Original software here computes offline geometry, loads and procurement comparisons only. There are no actuator interfaces. Keep assertions enabled. Use Python 3.11+, CadQuery 2.7.0, NumPy and SciPy. All volumes use mm³ and pose coordinates use mm.

The [geometry input list](headroute/sources.csv) documents the study versions. Require matching reviewed G34, G35 and S33 results, the registered L8, L9, K10 and L10-F layers and EE34 survey inputs. Earlier or partial snapshots may omit those studies. The inspection files can still be read without their dependencies. Never substitute vendor solids, change the canonical inventories to run a replay or execute unreviewed inputs. The comparison script checks the 712-line register and 193-order-group version.

Use an isolated scratch directory. Set PROJECT to the study checkout with G35 and the public cad folder, S33 to its results folder, G34 to its results folder, HEADSET to the directory containing l8 through l10, EE34 to the survey34 directory and ROLLUP to the checkout containing the reviewed procurement snapshot. Start at the project root with the G36 files. All paths below should be absolute if the inputs are in separate checkouts.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
ME="$PWD/studies/g36"
WORK="$(mktemp -d)"
T="$WORK/station"
G35="$PROJECT/studies/g35"
python -B "$ME/station.py" "$G35" "$S33" "$T"
python -B "$ME/loads.py" "$G35" "$S33" "$T"
python -B "$ME/angles.py" "$G35" "$T"
python -B "$ME/mission.py" "$T" "$G35/results" "$G34" "$EE34"
python -B "$ME/drawing.py" "$T" "$WORK/station.svg"
python -B "$ME/compare.py" "$ROLLUP" "$WORK/cost"
python -B "$ME/headroute/headroute.py" "$PROJECT" "$S33" "$HEADSET" "$WORK/assembly"
python -B "$ME/verify.py"
```

The comparison and integrated check read the bundled station geometry and [hardware](results/hardware.csv). Compare those against the new output first. To test a replacement, rerun those scripts in a separate copy with the replacement files, then re-audit every dependence. The [wheel replay](drive/replay.md) uses its own S33 exchange inputs. The [rolling-rail alternative](slides/README.md) can be recalculated with its standalone script in a scratch copy. It is excluded from G36 hardware.

## What to inspect

- [Three views](results/station.zip) contain 81, 77 and 65 named solids in order. Each STEP and BREP export is reread to check validity, dimensions and volume. STEP transfer uses 0.002 mm and 0.01 mm³ as digital exchange thresholds. They are unrelated to physical tolerances.
- [304 checks](results/actions.csv) include 245 intended clear conditions and 59 challenges. A challenge may be a deliberately oversized region or injected error. For example, a single coarse box fills the upper corners of the drawbar. Three independent Y bands bound its actual travel. The ramp, seating and pilot tests are separate.
- [Gate registration](results/pilot.csv) rechecks both complete gates through four offsets. [Forty-two tilt poses](results/pitch.csv) check all 35 moving components against the local station pieces. [Ninety integration rows](headroute/inspection.csv) include initial envelope rejections and 43 updated comparisons. The two obsolete camera screws are explicitly removed. Positive overlaps are retained in [the contact ledger](headroute/overlaps.csv).
- The [contact hull](results/retention.csv) and [ramp profile](results/ramps.csv) are ideal projected tests. A vanishing overlap at a screw, guide or mounting face may mean tangency. Compliant passage, shaft play, cable motion, manufacturing variation and loaded deflection require separate verification.
- EE34 energy carry-over includes its additional hardware and power sensitivities. The earlier [wheel screen](drive/sill.csv) is retained for traceability. Use [the newer mixed-load comparison](results/wheel.csv) for the G36 decision.
- [Increment rows](increment.csv) follow the extended register schema and stay excluded. The public procurement checker currently pins the 712-line engineering register, so keep these rows in their own file until coordinated approval. The station map is a separate exploration. Its 36 hardware instances are unrelated to the 2,033 parked design mappings.
