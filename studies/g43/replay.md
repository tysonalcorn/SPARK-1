# Offline independent review

Use Python 3.12 (verified with 3.12.16). Start in this directory. Check the separately supplied SHA-256 inventory before use. The ZIP contains original MIT research only. Vendor documents are linked, with no third-party CAD or other supplier files included. This is an excluded engineering study. No installation, machining, human handling, electrical connection, software deployment, procurement or operational authorization is conveyed.

```sh
python -B verify.py
python -B verify.py --cad
python -B verify.py --replay INPUT_DIRECTORY
```

The first step tests 41 result tables and 7,492 entries, all release flags, summary totals, decision boundaries and exception counts using the standard library. The CAD check reimports the thirteen-solid STEP and checks validity and volume. Replay uses CadQuery 2.7.0 with its Open Cascade dependencies. It creates a temporary directory, recomputes all 41 tables and compares each field in order. Intersections and contact volumes can differ by less than 0.0001 in their stated units. STEP metadata and plot encodings are excluded from numerical comparison. Plots may be regenerated separately with Matplotlib and NumPy in a disposable working copy via `python -B figures.py` and `python -B chart.py`.

For full replay, supply the **twelve** original input files side by side under INPUT_DIRECTORY with exactly the names and digests in [inputs](results/inputs.csv) and [additions](results/additional.csv). The two baseline files are S30 parts.csv and assembly.zip. Four coupon files are corner43.csv, corner43.zip, panel43.csv and panel43.zip from S43. Include the S42, L20, EE42, G42, R46 trade and L21 research ZIPs unchanged. These separate peer inputs require controlled handoff and may not all be in the main project. The B60 case is a dimension and mass comparison from EE43, linked to its product listing. Electrical route figures are cross-references to the peer studies and [G43 energy model](results/energy.csv). They do not replace a pack test. Independent arithmetic checks for the newest mass case can be run with just the two added archives and `python -B hermes.py INPUT_DIRECTORY TEMP_RESULTS`.

* [arms.py](arms.py) uses the original S30 geometry and R46 member ledger. To check 84 electrical mass substitutions and retrieve the incremental yaw sensitivities, use `python -B verify.py --ee43 SPARK-1-EE43-review.zip` with the separate archive SHA-256 `ff3777b0500dd7bb2b40d995f6ae8af771b0be5f62dca42b52302f97fc488cce`. This optional comparison is separate from the twelve-input replay.
* [hermes.py](hermes.py) recomputes the L21 715-entry sum, post fasteners and cable. It compares corresponding poses with the frozen L21 result before replacing the assumed base height. Low and high first moments use component bounds. [outer.py](outer.py) adds the alternate height and external scanner layers to the [occupancy](occupancy.py) calculation.
* [screen.py](screen.py), [ledger.py](ledger.py), [layout.py](layout.py) and [containment.py](containment.py) compare the lighter bases, restricted operation, support, steps, generalized contact loads, stock and shop processes. [fixture.py](fixture.py) and [challenge.py](challenge.py) generate original evidence for stationary shop review. No energized or mobile CAD was authored from a supplier envelope.
* [delta.csv](delta.csv) gives comparison quantities and exclusions. It is separate from the 41 result tables. Maintain one purchase scope per function. Never add these studies to the canonical parts roll-up.

Digital reservations are deliberately one-sided. Positive intersections can identify impossible volume claims without proving a supplier part collision. Zero intersection cannot establish assembly tolerances, unrestricted optics or force, material strength, stopping, service access or acceptable mounting loads.
