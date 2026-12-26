# R56 • Replay

Run from this report directory with Python 3 and assertions enabled. Use two separate unmodified public checkout roots, [R54](https://github.com/tysonalcorn/SPARK-1/tree/4b02e803ec2178a04341e9c0f35abdc59ffcb367) and [R55](https://github.com/tysonalcorn/SPARK-1/tree/1c94695973e8c5e5fa75b94f46a618ead5af065b). Set R54_ROOT and R55_ROOT to the directories containing their respective studies folders. The scripts read data only. Run individual files to reproduce particular results.

```sh
set -e
for name in support azimuth split balance rails coils six bench
do
  python3 -B "$name.py"
done
for name in ledger head shift
do
  python3 -B "$name.py" "$R54_ROOT" "$R55_ROOT"
done
```

The following Open CASCADE checks use CadQuery 2.7. Scripts read ASCII STEP or BREP and the matching order files. No application software or hardware interfaces are executed.

```sh
python3 -B seat.py
python3 -B shift.py "$R54_ROOT" "$R55_ROOT" --cad
for name in access inset service coexist tray systems
do
  python3 -B "$name.py" "$R54_ROOT" "$R55_ROOT"
done
```

Adjacent text logs are captured outputs. Numeric precision, iteration order and incidental diagnostics can vary. The complete frozen assemblies are omitted. Extra comparisons printed when a full original archive is present, including the archive line in systems.txt, are retained for audit. The reduced path rebuilds the scene from earlier public roots and new parts. IDs, bounds, volume and selected contact checks do not certify shape equality, manufacturing tolerance or a swept service path. The independent power solver uses numerical profiles and input hashes, with no private replay environment. See [scope](../scope.csv) and [native inputs](../native.csv). Statements explicitly attributed to the frozen studies are reported benchmarks. Only the independent analysis scripts and selected inputs are reproduced here.
