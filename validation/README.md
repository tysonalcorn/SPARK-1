# Reproduce the digital checks

Run from the extracted project root with Python 3.12 and assertions enabled. The review used NumPy 2.3.5, SciPy 1.17.0 and CadQuery 2.7.0. Use an isolated environment with separately obtained dependencies. No printer, controller, network service or connected hardware is needed for these checks.

| Command | Purpose |
|---|---|
| `python -B tools/check.py` | With NumPy, verify listed SHA-256 hashes, register order, 62 nested 3MF member hashes, dimensions, pose, triangle counts, geometric bed margins and volume discrepancies. |
| `python -B tools/loads.py` | With NumPy and SciPy, replay the frame studies and compare ten result tables. No CAD installation is needed. |
| `python -B tools/frame.py study.step` | With CadQuery, rebuild 23 frame solids, compare bounds and volumes with the parked BREP and retain the two rib receiver solids. Use a fresh output name. |
| `python -B tools/export.py review-output` | With CadQuery, regenerate all eight STEP modules in a separate directory and reimport, validating counts, solid validity, extents and volume. Use a fresh directory. |

File hashes establish integrity of this supplied snapshot. Re-export dates, serialization and ZIP metadata may change across runs. Check ordered geometry rather than expecting fresh STEP bytes to match. The manifest lists payload files, SHA256SUMS also covers FILES.csv and no file hashes itself.

## Numerical scope

The calculations consume [prior.csv](prior.csv), [swap.csv](swap.csv) and [supported.csv](supported.csv). These are model inputs, not scale measurements. The calculation reproduces 18 mass scenarios, 1,440 lower support screens, 432 post-face cases, 20 barrel sections, 14 local limits, 27 alignment cases, 27 clamp cases, 16 heel comparisons, 8 travel checks and 36 distribution cases. The separate [access table](access.csv) records earlier CAD inspections. Values are compared with small numerical tolerances.

The independent review findings in the [decision record](../docs/evidence.md) are additional constraints. Reproducing a failed screen confirms the calculation only. Qualification requires new evidence as listed in the [assembly map](../docs/assembly.md).
