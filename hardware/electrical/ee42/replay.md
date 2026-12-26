# EE42 evidence and replay

Original engineering under the project MIT terms. Vendor references are links. Case dimensions, price observations and part ratings are facts used for comparison. No commercial geometry, firmware, manuals or private files accompany this package. No repository or procurement change. Only numerical and geometric work. Review the identified sources again at any future design freeze.

## Standalone

Use Python 3.12 with CadQuery 2.7.0 and assertions enabled in this directory. The following verifies the 17 packaged result tables (4293 records), readback of three original STEP poses, selected positive and negative controls, energy conservation and 34 excluded comparison rows. The exported BOM delta repeats the internal file once for convenience.

    python -B verify.py .
    python -B overlap.py data regen/data
    python -B station.py regen/checks

The overlap calculation reads only the packaged phase table. It uses the low-current solution of the source equation separately during and after contact. The original result stays in place. The fixture generator is also independent of every upstream file. A new STEP export may change header time and entity order. Compare solids, dimensions, volumes and outcomes.

## Full derivation with separately controlled engineering inputs

Supply exact upstream originals as positional arguments. The code enforces file digests. Run these in addition to the standalone commands. Use an empty regeneration folder on each independent replay.

    python -B screen.py EE41-candidate.zip SPARK-1-G41-frozen.zip regen/data
    python -B overlap.py regen/data regen/data
    python -B g42check.py G42_RESULTS_DIR regen/data
    python -B key.py SPARK-1-S41-review.zip SPARK-1-G41-frozen.zip EE41-candidate.zip regen/checks
    python -B verify.py regen

| Controlled input | SHA-256 |
|---|---|
| EE41 electrical study | 3e407c2a73d9e660bb6a7550ecae8698f26fd1b0e7f50395e1c0fa231f312c1c |
| G41 frozen | 945a8d8f1d6f1f5208367fa0bce4766e393c8aa8fc7ced64d73f604b588e0078 |
| S41 tower | 39121fe2dd702beaaa3b7efb63d26131670083da924e2da9b776dfc826714c91 |
| G42 provisional compare.csv | 819b156c0dee6c8308f473ada9a9bbf100c0513979fae5a6a31406b5e95443a3 |
| G42 provisional traction.csv | d5899821002c73fc225dc6db3fd8ba9e3785bb7fecfc26878c058c672c351423 |
| G42 provisional stop-demand.csv | 5bbfcf7a29c5f08ba892c7cd7e25027f26e619c135e2e90458083f689f3679b9 |

The G42 cross-check covers only those three tables at their recorded identities and is separate from the G41 replay. The 40 gross-load cases, 1152 traction cases and 2304 stop cases test arithmetic. The exported stop summary selects the 60 mm/s subset. Later G42 revisions require reconciliation. The comments on the S42 service conflict come from a separate provisional fit review. The upstream conflict count is not part of the reproduced acceptance checks. All release flags remain zero.
