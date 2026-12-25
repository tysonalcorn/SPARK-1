# Independent replay guide

The installed envelope and five skin candidates are self-contained. Original SPARK-1 work under the project MIT license. No supplier CAD, manuals, firmware, application software, printer profiles or third-party code are distributed. Supplier and product names identify references only. Original project CAD is reused with ordered substitutions. CAD materials and diagrams are illustrative. CadQuery, OCCT, NumPy, Pillow and Blender are external tools.

From the repository root, with Python 3, CadQuery 2.7.0 and NumPy 2.3.5, run the stand-alone readback.

```sh
python3 -B studies/s36/check.py
python3 -B tools/bom.py
sha256sum --quiet -c SHA256SUMS
```

The root checksum file covers the reviewed project baseline. This proposal's separate handoff manifest covers the additions. Do not edit the original checkout or regenerate its main procurement summary for this study.

## Rebuild in an isolated review copy

Use the exact originals in [inputs.csv](inputs.csv). Set R35 to the reviewed R35 tree root, G37 and L12 to the respective results directories. The S33 and G35 source files are available in the [public R35 studies](https://github.com/tysonalcorn/SPARK-1/tree/research/r35-reviewed-studies). The two later studies require their matching review bundles. Rebuild from those exact inputs, never a substitute support generation. Check all hashes. [G35 cover changes](analysis.py) are pinned separately in the calculation. EE36 and R38 are external comparison evidence. Their files are not imported.

```sh
M=studies/s36
python3 -B "$M/build.py" "$R35" "$G37" "$L12" "$M/results"
python3 -B "$M/access.py"
python3 -B "$M/leads.py"
python3 -B "$M/overlay.py"
python3 -B "$M/balance.py"
python3 -B "$M/analysis.py" "$R35"
python3 -B "$M/bridge.py"
python3 -B "$M/inventory.py"
python3 -B "$M/plates.py"
python3 -B "$M/check.py"
```

The full BREP inside Fixed.zip uses assembly.txt. The module STEP readback corresponds to [exchange.csv](results/exchange.csv). [Fixture coordinates](results/fixtures.csv) use contact.zip order. [Overlay coordinates](results/overlay.csv) use overlay.zip order. Registration.zip in lower case contains the separate, uninstalled balance experiment. CAD scripts regenerate numerical results and geometry. Compare IDs and tolerances after re-export. CAD and renderer versions may change bytewise output.

For the illustrations, set TMPDRAW to an existing empty, writable directory outside the project. Use Pillow 13 with DejaVu Sans and Blender 4.3 CPU. Both 960 × 1,320 images use an orthographic field of 1,510 mm. Trim sectors and amber optics are shader finishes on CAD only. The clearance solids omitted in both views are D24_exclusion, N40_keepout and the eight caster sweep/tool records.

```sh
python3 -B "$M/mesh.py" "$R35" "$TMPDRAW/group.gz"
blender --factory-startup -b -t 7 --python-exit-code 1 --python "$M/render.py" -- "$TMPDRAW/group.gz" "$TMPDRAW"
python3 -B "$M/sheet.py" "$TMPDRAW"
python3 -B "$M/diagram.py" "$TMPDRAW"
```

## Independent challenge requests

* Reproduce sign-sensitive contact reactions and repeat with gap, thermal registration, fastener preload scatter, hook pivot pry and a lost transverse tie. Require an independent load path on real rated structure.
* Compare bridge registration using actual pack pressure limits and evaluate pad compression, moment coupling and enclosure breach after any one fastener or support loss. A reduced strip calculation is insufficient.
* Model continuous lead, connector, lock and controller removal paths with identified supplier constraints. Check trapped tooling after receiver, yoke and shell installation. No power before mechanical isolation and electrical approval.
* Repeat the 70% axle challenge without constraining wheel load distribution to the desired split. Include real tire friction, floor deformation, brake tolerances and yaw reaction. A longitudinal balance does not resolve the fault.
* Compare the 10-second and 30-second grant profiles, service loads and measured stop reserve. Keep full-body hardware, auxiliary supplies and all arm/head safety provisions in the budget.
