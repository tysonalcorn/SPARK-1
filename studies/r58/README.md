# SPARK-1 · R58 independent engineering review

**Digital research only. Keep the installed S30 reference parked. No procurement, printing, fabrication, assembly, charging, energized tests, movement or autonomous operation approved.**

Retain the sculpted 629.7 × 630 × 1,219.2 mm envelope, four powered wheel positions, low batteries, long folding arm, tray and independently expressive head as design requirements. The side beam is a useful reference for level motion. On the studied 2% uphill crossing even ideal axle load distribution needs grip of at least 0.636 against the assumed 0.60. A lower-friction pivot alone cannot close this gap. Neither evaluated support arrangement establishes a controlled crossing or a safe stop. Keep the supported fixed head as an inspection comparison only. The final design still needs independently retained head motion.

## Decision in brief

| Question | Independent result | What would change the decision |
|---|---|---|
| Can the walking beam handle an elevator sill? | At −1° entry the front-right tire lifts 0.512 mm and the safety roller engages. In one loaded model, grip 0.60 leaves at least 13.54 N·m unbalanced yaw at zero pivot bias. | Resolve real lip geometry, roller load, tread compliance, lateral grip and steering authority together. |
| Can either mechanism hold after one side loses contact? | On a 2% descent the driven tire can supply at most 18.37 N on the side design or 13.07 N on the rear among tested free-pivot cases. Both need over 21 N. | Keep independently braked contacts loaded across the width and show a yaw restraint path after loss. |
| Is the three-hour target practical? | EE55 draws 12.90 and 14.41 Ah from separate 15.60 Ah budgets in the cold base comparison. Adverse traction needs 15.84 Ah. Even the hypothetical 88% conversion case has only 3.02 W extra output before its peak-voltage guard is lost. | Establish exact drive, brake, converter and cooling loads across cold starts, braking, hold, undervoltage and restart. |
| Is the moving head retained? | A motor fault lasting into brake application gives 38.24° in a favorable 25 ms brake model, above 10°. The fixed trial still depends on independent support. | Require independent motor cutoff and a rated restraint on the load side, including loss of drive coupling. |

Start with the [mobility and contact analysis](report/findings.md), [mass, parts and assembly reconciliation](report/assembly.md), [receiver loads](report/mech55.md), [head analysis](report/head33.md) and [electrical limits](report/power55.md). The four-hour and autonomous multi-floor survey benchmarks remain open. Attended stops in a 730–923 minute schedule do not complete the uninterrupted autonomous benchmark.

## Evidence boundaries

[Replay instructions](report/REPLAY.md) distinguish independent calculations from CAD checks that require the complete engineering archives. [Source hashes](sources.csv) identify each input. [Scope](scope.csv) records every selected or omitted member. Only selected original text tables, review code and evidence are included. This is a comparison of alternatives, with no change to the canonical BOM. A zero release flag is a hold. A timing or geometry pass is local to that model.

Base comparison from [R57](https://github.com/tysonalcorn/SPARK-1/tree/17eeb8dd1e20452302fb9653f8ca9938415e97c5/studies/r57), earlier battery geometry from [R54](https://github.com/tysonalcorn/SPARK-1/tree/4b02e803ec2178a04341e9c0f35abdc59ffcb367/studies/r54). Preserve these independent revisions. No supplier assets are redistributed.
