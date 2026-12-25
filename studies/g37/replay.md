# Reproduce the digital review

This is an additive study. It depends on earlier project study layers that may be under separate review. If any dependency is absent, inspect the supplied cross-sections, CAD and results and defer the full replay. Do not silently substitute other revisions. Keep all scripts offline. No G-code, actuator control or hardware operation is involved.

## Standalone inspection

From the project root, Python 3.11+ with assertions enabled can check the recorded adverse controls and ZIPs. The optional re-import uses CadQuery 2.7.0. Installations and package changes are outside this review.

```sh
python -B studies/g37/verify.py
python -B studies/g37/verify.py studies/g37/results --readback
```

The five earlier assemblies and X2 total 910 view occurrences. Each generator exports and re-imports BREP and STEP, checks ordered volumes and bounds, then records its CAD index. Internal topology order and text spacing can differ between kernels. Do not sum view counts into procurement. The 2,840,096 candidates in the 42-pose drawbar check include axis-aligned pruning. Only overlapping bounds require exact common-volume evaluation. Exact tangency is a zero-volume result with no tolerance margin.

## Full replay

Use an isolated checkout containing the unmodified 712-line engineering register and 193 procurement groups, original S30 CAD, the G35 study, and matching L10, L11, L12, S35, S36 and EE35 review inputs. Point G35 to the directory containing core35.py and its results. L10 is the design folder. L11, L12, S35 and S36 are results directories. EE35 is the drive35 directory. G36 is only needed for the optional independent [elasticity replay](section/README.md). Use pre-reviewed inputs and the explicit checks in [common.py](common.py), [drive.py](drive.py), [matched.py](matched.py) and [ports.py](ports.py). S35 anchors are checked after normalizing trailing whitespace per STEP line. The two historical encodings normalize identically. The stored S35 and S36 bodies are different engineering comparisons.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
M=studies/g37
OUT="$REPLAY/results"
mkdir -p "$OUT"
for item in capture axle stroke benchX
do
    python -B "$M/$item.py" "$G35" "$S35" "$L10" "$L11" "$OUT"
done
python -B "$M/ports.py" "$G35" "$S35" "$L10" "$L11" "$OUT" "$L12"
python -B "$M/stripes.py" "$G35" "$S35" "$L10" "$L11" "$OUT"
python -B "$M/support.py" "$OUT"
python -B "$M/drive.py" "$S35" "$EE35" "$OUT"
python -B "$M/matched.py" "$S36" "$OUT"
python -B "$M/sections.py" "$OUT"
python -B "$M/verify.py" "$OUT" --readback
```

Set REPLAY to a new writable scratch directory before use. The [register generator](register.py) refreshes only the comparison CSV beside itself after checking the original procurement inputs, so run it in a disposable copy. The [independent station study](section/README.md) includes the solver, meshes specified programmatically and section tables. Its g37 subdirectory refers to the thickened B channel only.

## What a pass means

The checker intentionally preserves the blocked late fasteners, failed early pin, stop and boot checks, lost-side failures, adverse compliance case and brake problem. A passing replay reproduces those failures too. Positive geometric reserve excludes production tolerances unless they are expressly modeled. Unverified physical load paths, overhangs, connector retention, compliant contact, energy acceptance and braking remain unresolved.
