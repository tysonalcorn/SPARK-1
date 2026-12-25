# Reproduce the L9 review

Use a **scratch copy** of the public S30 repository with the sibling [L8 directory](../l8/README.md) included. The S30 baseline has 2,033 CAD records. Use the canonical register and its occurrence map. The original 40-line baseline also works for historical replay. [L8 load checks](../l8/review.py) pin the exact assembly, register and ordered head BREP. [Ledger checks](bom/ledger.py) verify the BOM against the checkout inventory and use the ten original study categories. Preserve the original root manifests and keep assertions enabled.

## Offline checks

Run in this directory. The first three commands use SHA-256 and the Python standard library. The audit also rebuilds all five generated BOM tables in temporary storage.

```sh
sha256sum -c SHA256SUMS
python3 -B ../l8/audit.py
python3 -B audit.py
```

For a geometry replay use Python 3.12, CadQuery 2.7.0, cadquery-ocp 7.8.1.1.post1, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, ReportLab 4.4.10 and g++ with C++17. These commands overwrite generated data in the scratch copy. Never replace reviewed inputs in the master checkout just to get a matching checksum.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
out="$(mktemp -d)"
python3 -Bu model.py cad
python3 -Bu coupons.py cad
python3 -Bu sections.py results
python3 -Bu access.py cad results
python3 -Bu survey.py survey
python3 -Bu keeper/check.py
python3 -Bu restraint/geometry.py
python3 -Bu restraint/loads.py
python3 -Bu power/screen.py
python3 -Bu power/slew.py
python3 -Bu bom/ledger.py bom
python3 -Bu ../l8/mesh.py "$out"
python3 -Bu plates.py "$out" figures
python3 -B guide.py SPARK-1-L9-Review.pdf
```

Compare names, bounds, volumes and numeric tables where kernel or compression versions change bytes. [Power replay](power/README.md) optionally accepts external EE32 results for cross-checking. No external study is necessary to reproduce the standalone calculations. This package does not run a machine, slicer, sensor, controller or robot application.

## Provenance

Original project code and authored records fall under the [repository MIT license](../../../../LICENSE) and [notices](../../../../THIRD_PARTY_NOTICES.md). N9 and the two sectioned coupons derive from project-native BREP. Ordered names accompany both compounds. Purchased parts are simplified project gauges. [L8 origins](../l8/PROVENANCE.md) describe retained inputs. Offline rendering uses the in-tree L8 rasterizer with a transient local mesh cache. Figures show the actual registered design with selected occluders hidden and an exploded or sectioned state where noted. Raw triangle caches, compiled objects, manufacturer files, third-party drawings, footprints, profiles, logos, machine commands and application software are excluded.

[MANIFEST.csv](MANIFEST.csv) lists every L9 payload file by relative path, bytes, SHA-256 and role. [SHA256SUMS](SHA256SUMS) also covers that manifest and omits itself. These local records are separate from both L8 and the root inventory. Supplier names and URL references document factual dimensional, rating and price comparisons. No external source is redistributed.
