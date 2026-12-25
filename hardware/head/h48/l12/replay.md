# L12 offline replay and ownership

Original engineering work for the MIT study. No supplier models, photos, drawings, footprints, software or machine commands are bundled. All component envelopes are reconstructed proxies. Follow source links for current dimensions and terms. Only the relative L12 folder changes. Keep the canonical root BOM and shared inventory untouched. This is a local candidate for independent review.

Use a disposable copy with the S30 CAD and L8 through [L11 dependencies](../l11/replay.md) present. Include the reviewed L10 price corrections, S33 frame, G35 results, G36 results and quantity-corrected 712-row master BOM. The L12 change archive is incremental. It depends on the local L11 and G36 reviews and will not replay on the parked main by itself. Check SHA256SUMS before regeneration. Reproduce with the [L9 environment](https://github.com/tysonalcorn/SPARK-1/blob/7637ac60ade4de3295843c39e505424480a096f1/hardware/head/h48/l9/replay.md), CadQuery 2.7.0, NumPy, SciPy, Pillow, ReportLab and C++17. Poppler renders the PDF preview. Keep assertions enabled. No network, hardware or device access.

From this directory set positional arguments to the folder with Frame.zip and parts.csv, the one with G35 cassette.zip and its two registers, the one with G36 station.zip and hardware.csv, and the canonical BOM.csv. [Input digests](../l11/stack.py) and [station pins](body.py) are verified before combining. In a scratch copy the equivalent paths are studies/s33/results, studies/g35/results and studies/g36/results.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
sha256sum -c SHA256SUMS
out=$(mktemp -d)
python3 -B stay.py
python3 -B access.py
python3 -B yaw.py
python3 -B body.py "$1" "$2" "$3"
python3 -B sweep.py "$1" "$2" "$3"
python3 -B ledger.py
python3 -B make/audit.py
python3 -B cost/process.py
python3 -B cost/parked.py
python3 -B render.py "$out"
python3 -B guide.py "$out"
pdftoppm -f 1 -l 1 -scale-to 1830 -singlefile -png SPARK-1-L12-Review.pdf SPARK-1-L12-CAD
python3 -B audit.py "$4"
```

[Head loader](head.py) applies the N9 replacement ledger and K10 rails. [Stay delta](results/stays.zip) is 28 named bodies replacing the 56 pipe-delimited identifiers in [stays.csv](results/stays.csv). [Mounts](results/mounts.zip) substitute directly per the current [register](results/register.csv) in place of the L11 layer. J11 names retain their previous logical slots where possible. No simultaneous L11 mount insertion. [Yaw study](results/yaw.zip) is independent and rejected. Exclude it from L12. Each ZIP uses an ordered parts.txt list and parts.brep. The reviewed ZIP inventory uses SHA256SUMS plus MANIFEST.csv. Repeated OCCT triangulation and solid serialization can differ between platforms. Check counts, intersections, distances, critical dimensions, failures and all external source assumptions on replay. The witness ledgers deliberately preserve negative results and unsupported geometry.
