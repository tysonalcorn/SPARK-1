# Reproduction and scope

Use Python 3.10 or newer with assertions enabled. From this study's directory run `python3 -B report/check.py` for the offline tests. The runner verifies the SHA-256 and size of every selected CSV, then compares each result with its text receipt. It does not execute any upstream generator or issue hardware commands.

* `catalog68` and `subtotal68` check mutually exclusive baskets and count reviewed quantities, unresolved rows, priced work and alternative substitutions. Carry currency columns separately.
* `energy68`, `module68`, `cross68` integrate electrical stages, reconcile the four drive modules, and apply the parked-to-moving head mass difference once. These are inherited duty assumptions. A real mission still requires controller, pack and route data.
* `service68`, `stop68`, `station68`, `neck68` evaluate handling faults, support reactions, timing, deceleration and pickup limits.
* `bay68`, `book68` and `dispatch68` check the EE68 host revision, purchase quantities, shop boundaries and independent supply budgets.
* `door68` checks grip coordinates and continuous straight translation against projected bounds. `print68` recounts the current 26 solo-plate records. Neither runs motion or slicing software.

S63-P, G66 B, EE67 and L45 refer to the project CAD, a mounting comparison, electrical estimates and alternative head studies respectively. EE68 includes an earlier S63-P snapshot. The separate frozen S63 archive defines the final housing geometry. The separate E67L tables document accounting substitutions. See [sources](../sources.csv) for the exact original archive SHA-256 values and [scope](../scope.csv) for each member's inclusion status. Empty exact-copy cells indicate exclusions. This is a portable audit selection, not complete editable build data.

## Optional source comparisons

The [original R65 duty table](https://github.com/tysonalcorn/SPARK-1/blob/327029fda46a03231e8daf0ed57dfb06313a2597/studies/r65/EE64/hardware/electrical/ee64/tables/duty.csv) is also G66's ee64.csv. Run `python3 -B report/factors68.py duty.csv` to reproduce [18 derived energy factors](slope68.csv). The script checks the source digest. The original table is omitted to avoid duplication.

Five local CadQuery 2.7 checks require the original project snapshots, outside the public selection. SHA-256 values are enforced in the scripts. Only the code and the receipts are here.

* `native68.py` takes the L44 archive with digest 2c432a2bb6c8743cc8093288f2f48ccbd875b653ffa3c380f34c4993e1a80b16. See [L44 readback](native68.txt).
* `pan68native.py` takes the G66 and EE67 source archives in that order. See [interference volumes](pan68native.txt).
* `host68native.py` takes S63-P.zip, S63PL45.zip and S63PY45.zip in order from the S63 and L45 snapshots. See [host readback](host68native.txt). It checks positions of selected components and the total envelope. It does not test every pair.

* `shield68native.py` takes S63-P.zip alone for the [combined travel and roll check](shield68native.txt).
* `bay68native.py` takes the full S63 and EE68 archives respectively. The [fixture check](bay68native.txt) converts the archived STEP bodies, validates identities and excludes the four inherited pan parts only once. Underside clips stay in the seated test and are excluded for withdrawal.

The new study adds evidence only. Main and [R67](https://github.com/tysonalcorn/SPARK-1/tree/54c7bd9939e153a94b46623266ef4b462b606403/studies/r67) remain separate references. Physical tests, authorization and release are outside this review.
