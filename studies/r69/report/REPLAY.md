<!-- SPDX-License-Identifier: MIT -->
# Offline checks

From the root of the reviewed branch run `python3 -B studies/r69/report/check.py` using Python 3.10 or later with assertions enabled. The standard-library replay verifies selected source bytes and compares fresh numerical results with the saved text. It does not import a private environment or contact hardware. The original isolated head calculation `L46/studies/l46/dynamics46.py` is additional source material. Run it only in a disposable directory because it writes its own tables.

The checks recalculate cost scope, load and energy bounds, door geometry, service projections, yaw sensitivities and contact groupings. Where the source provides optimized results or Boolean witness rows, recounting those rows is distinguished from solving the original model. The native receipts record separate checks.

## Optional native comparisons

From `studies/r69`, CadQuery 2.7.0 can perform the following checks **only when the optional geometry files are present**.

```sh
python3 -B report/publiccad.py S64/studies/s64/exchange
python3 -B report/regen69.py L46/studies/l46
```

The first also accepts `--text-only` for byte and record checks. The second imports project source and rebuilds the two head models in memory. The sources used here contain no control commands. The CAD files are loose ASCII. The text selection omits those models and build-source dependencies and retains the check scripts and their original results.

With a local copy of the [prior R68 tree](https://github.com/tysonalcorn/SPARK-1/tree/7352786667fd31b43c58b31fde31036fae55d931), `python3 -B report/baseline69.py PATH_TO_R68` checks the inherited panel and cost tables. Supplying the exact S64 archive instead checks the original meshes too. `door69.py S64/studies/s64/out PATH_TO_PINDEX` additionally recomputes the 14 height bands. Only the compact extents are required by default.

The archived full native inputs are outside this selection. With access to the exact project archives use `python3 -B report/cad69.py G67_ZIP EE68_ZIP` for the older harness and `python3 -B report/route69.py G67_ZIP EE69_ZIP` for the revision. The scripts enforce their source hashes. The independent readbacks are in [earlier wiring](cad69native.txt), [revised wiring](route69native.txt), [panel](baseline69native.txt), [door](gauges69native.txt) and [head](regen69native.txt) receipts. No other full-assembly reproduction is claimed.
