# L19 public replay note

**Research only. Keep both supports unloaded and all motion locked.** This note replaces the original coordination page for public reading. Its original digest remains in the [frozen manifest](../../../../studies/r45/sources/SPARK-1-L19-FILES.csv). The 53 engineering records retain their original hashes. Use the [public preparation procedure](../../../../studies/r45/PUBLIC.md) first.

The local reconstruction supplies the earlier [role ledger](https://github.com/tysonalcorn/SPARK-1/blob/242759aabd9d43e75986785785afe4fbe366af1d/hardware/head/h48/l13/results/old.csv) from R39 and the matching tower and cradle data from [S41](../../../../studies/s41/results/tower.csv) and [G41](../../../../studies/g41/results/Cradle.csv). The 985 retained study solids consist of 331 fixture, 590 upper and 64 collar solids. The W and C views are alternatives. Keep the yaw reservation separate. Neither support qualifies for lifting, operation or installation.

Run the following only in the disposable output folder `study/hardware/head/h48/l19`. Use CadQuery 2.7.0 with OCP and NumPy. Preserve the initial output for comparison. The supplied images remain available without rebuilding the optional views. The renderer scripts require a separate earlier L8 input which is outside this set.

```sh
python3 -B model.py
python3 -B validate.py peers/tower peers/Cradle
python3 -B adapter.py peers/tower peers/Cradle
python3 -B sequence.py
python3 -B screen.py
python3 -B delta.py
python3 -B yaw.py
python3 -B adaptive.py
```

Use the ordered identifiers and adaptive volume checks when comparing regenerated CAD. Header times and geometry kernel serialization can change. The frozen `verify.py` requires the original 54-member container, so use the public preparation checks for this distribution.
