# Offline replay

All files here are project-original sources, calculated tables or renderings. MIT applies to original work. External product pages support dimensions and prices only. No supplier models, manuals, footprints or images are included. The earlier L8 and L9 engineering studies and the public S30 CAD are prerequisites. Preserve their original inventories. Never apply a new BOM over an older snapshot to make a checksum pass.

From a disposable project copy with L8, L9 and L10 siblings, in the L10 directory. Follow the [L9 environment](../l9/replay.md). Use the separately verified 712-row public register and matching cad/parts.csv for the cost scripts. When those already exist at the project root use the value below. Otherwise supply the absolute path to that public checkout for root. Keep assertions enabled.

```sh
set -e
root="$(cd ../../../.. && pwd)"
out="$(mktemp -d)"
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c SHA256SUMS
python3 -B audit.py "$root/BOM.csv"
python3 -B ledger.py "$root/BOM.csv"
python3 -B reviewcost.py "$root"
python3 -B costmake/estimate.py "$root"
python3 -B unify.py "$root/BOM.csv"
python3 -Bu mount.py
python3 -Bu fit.py
python3 -Bu optic.py
python3 -Bu cross.py
python3 -Bu close.py
python3 -B audit.py "$root/BOM.csv"
python3 -Bu ../l8/mesh.py "$out"
python3 -Bu art.py "$out" "$out"
python3 -B guide.py SPARK-1-L10-Review.pdf "$out"
pdftoppm -scale-to 1850 -png -f 1 -l 2 SPARK-1-L10-Review.pdf plates/study
```

Replay [K10 scripts](neck/README.md) before mount.py if rebuilding the two archived rails. Their isolated checks use L9. The optional 40 lower stand comparisons require the referenced S32 study separately. Six corrected L9 files allow its ledger and audits to run against either register version. Preserve those files as a set. The correction checks current ownership while retaining the original 14-column historical tables. The full [identity audit](audit.py) accepts the later 712-row file as an explicit argument. Without arguments it tests saved tables and BREP record lists.

Use native solid names from each parts.txt in order. Both BREP files are already world-aligned. This candidate depends on the corrected six L9 paths in the same change. Include the L9 update and refresh root inventories only when merging the reviewed engineering change. motion.py from the separate G34 work is not required. This study uses its arm datum conventions in an independent solver. The render cache is rebuilt from L8, then each L9, K10 and stationary substitution is tessellated from the reviewed solids. The resulting images show 2,126 renderable records before view culling. Exclude eight caster tool and sweep gauges and the optically clear eye cover. The two service views isolate the parts and displace the optic cover and deck hardware for clarity.

Check counts, hits and toleranced values after regeneration. Mesh order, floating-point data, PDF rasterization and compression can vary. A zero-volume Boolean alone cannot prove separation. Do not use raw C1, D455, commercial fastener or threaded gauge solids as fabrication geometry.
