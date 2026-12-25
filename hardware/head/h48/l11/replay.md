# Offline replay

The public S30 CAD and original [L8](https://github.com/tysonalcorn/SPARK-1/blob/7637ac60ade4de3295843c39e505424480a096f1/hardware/head/h48/l8/README.md), [L9](https://github.com/tysonalcorn/SPARK-1/blob/7637ac60ade4de3295843c39e505424480a096f1/hardware/head/h48/l9/replay.md), [L10-F](https://github.com/tysonalcorn/SPARK-1/blob/7637ac60ade4de3295843c39e505424480a096f1/hardware/head/h48/l10/replay.md), S33 and G35 studies must be available together. Use their pinned inputs in a disposable copy. No network, device, printer or robot connection is needed. MIT covers original engineering files. No external models, diagrams, photos, code, data sheets or PCB footprints are bundled. The PDF uses original BREP tessellations with built-in typefaces. Product pages linked from the register and engineering notes support dimensional and cost comparisons only.

Use the L9 Python and CAD environment, plus ReportLab, a C++17 compiler, SciPy, Pillow and Poppler for the plates. Use the published quantity-corrected 712-row, 26-column BOM and 193-group procurement register. Set the three input directory arguments to the root with that BOM, the S33 root with studies/s33/results, and the G35 root with studies/g35/results. If all three are in one scratch tree, supply the same root three times. Keep the earlier manifests intact. This study includes the four L10 cost classification and checksum corrections.

From this directory, with those three positional parameters set, the following is the complete L11 replay. Use an empty temporary rendering folder. Keep assertions enabled.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
base="$1"
s33="$2"
g35="$3"
src="$s33/studies/s33/results"
ref="$g35/studies/g35/results"
out="$(mktemp -d)"
sha256sum --quiet -c SHA256SUMS
(cd ../l10 && sha256sum --quiet -c SHA256SUMS)
python3 -B audit.py
python3 -B home/compare.py --bom "$base/BOM.csv"
python3 -B delta.py "$base"
python3 -Bu stack.py "$src" "$ref"
python3 -Bu pods.py "$src" "$ref"
python3 -Bu service.py "$src" "$ref"
python3 -Bu limits.py "$src" "$ref"
python3 -Bu sight.py "$src" "$ref"
python3 -Bu neck/fixture.py
python3 -Bu neck/host.py
python3 -Bu neck/compare.py "$s33"
python3 -B neck/checks.py
python3 -B neck/prices.py
python3 -Bu ../l8/mesh.py "$out"
python3 -Bu visual.py "$src" "$ref" "$out" "$out"
python3 -B guide.py "$out"
pdftoppm -scale-to 1850 -png SPARK-1-L11-Review.pdf "$out/page"
python3 -B audit.py
```

[Inputs and exclusions](stack.py) verify Frame.zip and parts.csv plus cassette.zip, carrier.csv and transfer.csv. G35 seated, pinned and transfer views contain 58, 54 and 36 bodies respectively. The original oriented products in results/mounts.zip are a direct replacement list against the 2,131-record scene, with each nonempty replaces ID removed once. Match parts.txt in order to parts.brep and [register](results/register.csv). Caster and tool bodies stay in the interference checks. [Cap](results/cap.zip) and [neck fixture](neck/fixture.zip) are separate bench gauges. Keep them out of the vehicle. [Cost replay](home/README.md) checks regeneration without modifying canon. The independent paid-vs-owner calculation excludes both the newly proposed sensors and fixture.

The audit checks selected digital results including deliberate failures. Check the original inventories before regeneration, then compare counts, numeric values and rejected cases. Different Open Cascade builds can change tessellation, serialized geometry or rounding. A fresh public snapshot requires provenance review and refreshed root inventories by its maintainer. The local comparison commit is not an integration branch for a different root.
