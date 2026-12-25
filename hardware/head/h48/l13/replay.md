# L13 • Reproduce the local review

This is an **incremental MIT engineering study** relative to [the L12 head](../l12/README.md). The entire directory hardware/head/h48/l13 contains original offline study files. It needs the reviewed predecessor dependencies through L12. Follow [the L12 reconstruction notes](../l12/replay.md) for earlier archives. A checkout with only S30 will not reproduce this review. No legacy history, supplier files or supplier model data are bundled. Product and material references are links only. All commercial shapes are original simplified interface gauges. Reproduce in a scratch copy. Do not send the files to a machine or connect a device.

## External inputs

| Input | SHA256 |
|---|---|
| S36 Fixed.zip | 73d5eba59e4301e372f40cbade239a43be0d7d26586455aa50f1f54d8561a9d6 |
| S36 installed.csv | 4e8cd04508dbd3688e48d14b34fbe828a74eb1c071c9432ab1129ca24ade765e |
| Published procurement/orders.csv | dd6ac40b3adf6be0aa82cfc37b8086a716e99d420e183e05d6c0d3387874868c |

S36 is a separate fixed-pack analysis snapshot. Do not substitute a later body or an X cassette export silently. Provide the directory holding the first two files as argument 1, the actual 193-group orders file as argument 2. Use Python 3.11+, CadQuery 2.7.0, NumPy, SciPy, Pillow, ReportLab, C++17 and Poppler as in L12. Enable assertions. Print and render code generates inspection media only. The lightweight audit first checks the recorded tables without requiring S36. Subsequent commands rebuild them with the supplied files.

```sh
set -e
out=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
export XDG_CACHE_HOME="$out/cache"
sha256sum -c SHA256SUMS
python3 -B audit.py
python3 -B core.py
python3 -B check.py "$1"
python3 -B insert.py
python3 -B stage.py "$1"
python3 -B service.py "$1"
python3 -B motion.py "$1"
python3 -B coupon.py
python3 -B cost/split.py
python3 -B cost/scenarios.py
python3 -B ledger.py "$2" "$1/installed.csv"
python3 -B audit.py
python3 -B ../l8/mesh.py "$out"
python3 -B render.py "$out" "$1"
python3 -B guide.py "$out"
pdftoppm -f 1 -l 1 -singlefile -scale-to 1830 -png SPARK-1-L13-Review.pdf SPARK-1-L13-CAD
```

- Each archive under results contains parts.txt and an ordered Open CASCADE parts.brep. [Core](core.py) applies the earlier [head and stays](../l12/stay.py), writes [the prior scope](results/old.csv), new [commercial reference gauges, fasteners and structural parts](results/new.csv) and [slim gauge probes](results/tools.zip). [S36 load](check.py) removes the 152 outgoing IDs plus six superseded body screws. [Insert edits](insert.py) replace eight keyed upper parts after the core check. The local panel collision trial covers upper parts. These edits are applied to the radii, mass, CG and art in [motion](motion.py) and [render](render.py). No stale upper bounding box is used as an internal clearance result. The 16 boss additions lie inside the original panels' overall bounds. [Insertion](service.py) and [vertical transport](stage.py) are staged below the crown. [Coupon](coupon.py) checks shared edges after quantizing to 0.00001 mm. Each coupon or cover is placed on a separate bed.
- Staged assembly and anonymous comparison surfaces have deliberately different fidelity. The CAD tests retain nominal mating contact and simplified thread cylinders. Follow the earlier scene Boolean thresholds and small-volume tolerances in the imported analysis modules. Re-run alternate contact methods where co-planar faces or near-zero margins matter. [Motion](motion.py) regenerates the named trigger profiles, body and head clearance bounds and missing-stay calculations. Plate-radius bounds and annular probes omit the intended central rotating stem fit. The upper body is registered to the neutral stance only. R38 scanner and delay observations are independent review inputs summarized in [the decision](review.md). They were not measured here.
- [Scenario generator](cost/scenarios.py) and [cost boundary](cost/split.py) verify their existing CSVs by default. Use their separate --write options only in a disposable copy if intentionally regenerating. [Ledger](ledger.py) produces the order crosswalk, partial comparison and incremental delta. The [catalog prices](quotes/fasteners.csv) are transcription snapshots. The nominal fastener maximum-size and insertion observations in [the review](quotes/fasteners.md) are additional one-time fit checks with a stated method. The replayed [sequence](results/sequence.csv) uses a separate, continuous maximum-head transport envelope.
- [Rendering](render.py) reuses the L8 mesh cache only for unchanged records, rebuilds revised native members and draws the actual body ribs. Palette choices aid inspection. No lighting realism or measured optical output is implied. [Guide](guide.py) composes the three technical sheets. Solid serialization, mesh tessellation, fonts and raster bytes can vary. Compare tolerances, counts, failures and loads as well as the delivered hashes. Only the files in this local study change. No common manifest or pricing baseline is regenerated.
