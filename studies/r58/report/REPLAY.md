# Repeat the R58 calculations

Use Python 3.11+ with assertions enabled. Run in this directory. R57 is a read-only checkout or extracted public tree at [17eeb8dd1e20452302fb9653f8ca9938415e97c5](https://github.com/tysonalcorn/SPARK-1/tree/17eeb8dd1e20452302fb9653f8ca9938415e97c5), with studies/r57 beneath the root. Use the path to that root below.

```sh
R57=/path/to/R57
for check in ledger catch grip58 mech55
do
  python3 -B "$check.py" "$R57"
done
for check in nose power55 head33
do
  python3 -B "$check.py"
done
python3 -B edge58.py
```

The first seven scripts use the standard library only. The last one uses NumPy 2.3.5 and SciPy 1.17.0 with HiGHS. Compare stdout with the same-stem .txt files. Numeric rounding can vary slightly across versions. No controllers, network or hardware I/O are involved.

| Script | Reconstructs | Inputs taken as assumptions |
|---|---|---|
| ledger | Signed inventory, moments, alternatives and electrical quantities | Previous Q ledger, component allocations and prices |
| catch | Reactions and available braking after contact loss | Near-rigid floor, free pivots, nominal catch locations and roller resistance excluded |
| grip58 | Four-tire friction feasibility via convex clipping | Geometry, nominal gravity, trial efficiency, CG offsets and equivalent resistance |
| mech55 | Legacy impact point, joint load distribution, beam compliance and secondary fault | Supplied articulated energy and static reaction, simplified linear beam and joint model |
| nose | Nose-wheel lip interception under oblique entry | Rigid circular sections, prescribed effective contact widths |
| power55 | Separate-rail capacity and voltage with 5 s integration | EE55 duty, chart, resistance and converter assumptions |
| head33 | Post loads, signed head masses, air-gap sensitivity, stop work and travel | Supplied inertia, external assist, ideal brake step |
| edge58 | S53 rigid contact witness and traction with a passive roller | Independent longitudinal wheel slices, no lateral reaction or compliance |

The signed ledger and dynamics are sensitivities, not simultaneous hardware qualifications. Read [the scope table](../scope.csv) to identify source rows. Original frozen filenames, including relative references inside CSV cells, are preserved even if the referenced engineering files are outside this selection.

## Optional CAD replay

Only [parks.py](parks.py) requires complete input bundles beyond the public text selection. [parks.txt](parks.txt) records the run. Use CadQuery 2.7 with the exact S53, G55 and EE55 archives identified in [sources.csv](../sources.csv) and the [R54 public snapshot](https://github.com/tysonalcorn/SPARK-1/tree/4b02e803ec2178a04341e9c0f35abdc59ffcb367). The branch omits archive containers, native geometry, exchange files, renders and production files. Without those inputs the CAD check cannot be independently repeated from this branch alone. Do not substitute another revision.

```sh
python3 -B parks.py /path/to/R54 /path/to/S53/studies/s53 /path/to/G55/studies/g55 /path/to/EE55/hardware/electrical/ee55
```

The CAD test checks changed-neighbor positive volumes after broad-phase bounding-box filtering, local driver gauges and specified seated states. It omits full tolerance and loaded sweeps. A successful replay confers no physical approval.
## Cross-study identities

Run `python3 -B identities.py` to compare the recorded identities. A same-name S52-complete.zip differs between the L33 and S53 sources. S53 assembly.py uses only the older file's order list to identify replacements. The list matches byte for byte. The BREP differs and is not a permissible interchangeable input. The actual quad baseline, L32 head input and F options are unambiguous. With the full archives only, the second command prints the inner stream identities stored in [order.txt](order.txt).

```sh
python3 -B identities.py /path/to/L33/S52-complete.zip /path/to/S53/studies/s53/in/S52-complete.zip
```

