# SPARK-1 R47 independent review

Read SPARK-1-R47-HANDOFF.md for the decision, EVIDENCE.md for boundaries and EXTERIOR.md for the visual comparison and separate S44 interface suggestion. Research only. No fabrication, motion, release or branch staging.

## Replay

1. Extract into a new folder and run `sha256sum -c SHA256SUMS`. Preserve an untouched copy. `sources.csv` identifies inputs by exact digest and filename. Place those files in `inputs/` beside this document. `members.csv` identifies each member of the five current frozen studies. Prior inputs include the [public S30 CAD](https://github.com/tysonalcorn/SPARK-1/tree/111f0800b9665d278829ec153df25a1536158e7b/cad). The original archives, reference pictures and vendor documents are separate dependencies. No upstream scripts are invoked.
2. From that folder run `python3 -B combined.py` and `python3 -B power/check.py`. These use Python's standard library with the supplied zledger.csv and bayhits.csv tables. The expected summaries are combined.log and power/results.txt. This independently checks the candidate ledgers, power and tolerance arithmetic. It does not repeat the kernel geometry automatically.
3. For solid reproduction, use Python with CadQuery 2.7.0. Run `python3 -B NAME.py` in this order, substituting cad, nut, stepped, bay, upper, centroid, arm, tabletop/check, tabletop/gauge. Re-run combined afterward. Allow for kernel-dependent differences at tiny intersections. The trial scripts write only review tables and summaries. Tables with a release field always use 0.
4. `python3 -B exterior.py` identifies the exterior records of the exact 1,977-body model and builds two editable integral relief samples from the early S44 surface datums in EXTERIOR.md. This optional part of the review emits r47-cowl-study.step and exterior.csv and checks reimport and the added feature clearances. The STEP export date may vary. The S44 suggestion is excluded from the frozen inputs, CG, cost and performance results. Neither this suggestion nor the supplied studies has been qualified.

Original review work for SPARK-1, MIT. All third-party names and findings are factual source references. No supplier CAD, manuals, original reference images or application software are included.
