# Offline replay

Use Python 3.12 with CadQuery 2.7. Leave assertions enabled. Place a separate checkout or extracted source tree for [R54 commit 4b02e803](https://github.com/tysonalcorn/SPARK-1/tree/4b02e803ec2178a04341e9c0f35abdc59ffcb367) beside this study. From this report directory, replace R54_ROOT with the absolute path to that checkout's root, the directory containing studies. No download or device connection is performed by these scripts.

```sh
python3 -B basis.py R54_ROOT
python3 -B mobility.py R54_ROOT
python3 -B commercial.py R54_ROOT
python3 -B bench.py
python3 -B trail.py
python3 -B energy.py
python3 -B stop.py
python3 -B caster.py R54_ROOT
python3 -B mount.py R54_ROOT
python3 -B join.py R54_ROOT
```

Compare each output with the same-stem text file. The first line of caster.txt and first six of mount.txt record additional full-archive checks. Skip these lines in reduced replay. CAD reads may take several minutes. Open CASCADE versions and floating-point behavior can affect last digits. Geometry uses millimetres. Overlap reporting uses 0.0001 mm³ in the main pair screens. Mere contact, clearance under load and sweeping between poses require separate assessment.

- [Reference resolver](reference.py) checks hashes of four unchanged CSVs under R54. The CAD scripts also use R54's original `native` groups, `derived/drive` replacement map and S49F ledger. The unchanged surfaces and earlier budgets are not duplicated.
- [Native members](../native.csv) are ordinary uncompressed files. The order of L29/unit.brep is identical to L29/parts.csv. The two S50 added files give the 54-body native group and its ordered names. The G51 axle BREP follows axles.csv. All three EE52 STEP groups follow their same-stem tables. Only their required deltas are included.
- [Source inventory](../scope.csv) distinguishes all exact archive-level copies, pinned prior paths and exclusions. [exchange.py](exchange.py) documents the separate original-archive check only. It needs all seven full S50 exchange partitions, out/S50A.zip and out/readback.csv. Their results are preserved in exchange.txt. The public reconstruction uses the retained R54 solids and native deltas instead. The original controller foundation table is optional. Its independently computed extrema remain reproducible from the reduced station inputs.
- Numerical studies share the annotated limits in [DECISIONS.md](DECISIONS.md). No script issues instructions to the hardware. No construction, applications, external host sessions, data collection or operational tests are included.

