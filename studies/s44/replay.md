# Digital reproduction

Original engineering work. Use a disposable copy of studies/s44. Units are mm, g, kg, N, N·m and Wh as marked. No device I/O. Do not publish process profiles, vendor assets or external comparison images. No public branch change or build authorization.

## Checks without CAD dependencies

Use Python 3.11 or newer. The current joint.zip BREP and prior S44-body.zip each include the ordered IDs. The STEP export contains the 65 changes. The optional N40 STEP contains only the 44 bodies listed in [alternate.md](alternate.md). The table sample has its own STEP and independent coordinates. Run `python3 -B reconcile.py` from this directory. It checks ID coverage and rewrites the N40 crosswalk and moment tables. The comparison and service CSVs deliberately retain failures.

## Inputs outside this folder

Use exact verified SPARK-1 inputs. SHA-256 identifies each independently reviewed engineering snapshot or discipline submission. Confirm provenance before using any local source.

| Input | Digest or public revision | Used for |
|---|---|---|
| Parked public project | 111f0800b9665d278829ec153df25a1536158e7b | Canonical mappings and mass references only |
| SPARK-1-S43-review.zip | 94911cacd9a7b1d2027795a913846b2deddafdb30c5b169dba3c88804083cc8f | Historical panel seat and shared occurrence audit |
| SPARK-1-L21-review.zip | de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86 | 1,962-body source, palettes, raster utility |
| G43 | ac8ea8e0e717e01f552190f4a90d2317de55952029eaefe1f9ec0bf8b71cbfcd | Planar link mapping extract included |
| EE44 | 96e95b665e89e71b0fbdd637da76c03a51a22950ce49ada5db1825ebdaf15fd1 | Electrical cases and separate dispatch comparison |
| SPARK-1-L22-review.zip | 9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb | Current joint BREP, optics, exact mass and rendering |

Set L21 and L22 to local paths. CAD uses Python with CadQuery 2.7 and NumPy. Inspect saved geometry before rerunning exports. STEP headers and compression can change. Validate order, count, intersection evidence, centers and volumes.

```sh
python3 -B verify.py "$L21"
python3 -B access.py "$L21"
python3 -B service.py "$L21"
python3 -B archive.py "$L21"
python3 -B n40.py "$L21"
python3 -B masswork/load44.py "$L21"
python3 -B masswork/checkload44.py "$L21"
python3 -B arm.py
python3 -B reconcile.py
python3 -B transfer.py "$L22"
python3 -B integrated.py "$L22"
```

For the optional five-pair G44 screen run `python3 -B interface.py "$L21" "$G44_RESULTS"` with the directory of elbow.brep and elbow.csv. Both exact hashes are in the script. The G44 draft remains separate. [Load ledger](masswork/LOAD.md), [shared mass](masswork/MASS.md), [detached sample](table/README.md) and [offline plates](slice/README.md) identify the deeper source and profile checks. Use `slice/plates.py` for slicing and the top-level `plates.py` for illustrations.

## Rebuild the illustrations

Use Blender 4.3.2 Cycles, Pillow with DejaVu Sans, ReportLab and a C++17 compiler. Use an empty local CACHE directory and only the locally generated tessellations. Never load externally supplied pickle caches. For the current pictures set HEAD to an isolated unpack of the exact L22 ZIP. Follow its REPLAY.md through scene.py to generate studio.dat from the verified archive. Keep joint.zip as archived or check its byte digest before rendering. The raster program is original SPARK-1 source in the verified L21 archive. Color assignments are indexed in results/finish.csv. Facet tessellation, text metrics and sampling can change visible pixels. Both studio images share the same camera.

```sh
python3 -B mesh.py "$L21" "$CACHE"
blender -t 7 -b -noaudio --factory-startup --python-exit-code 1 -P final.py -- "$CACHE" "$HEAD" 30 1560 both
blender -t 3 -b -noaudio --factory-startup --python-exit-code 1 -P final.py -- "$CACHE" "$HEAD" 20 1450 side
cp "$CACHE/final-visibility.csv" results/L22-visibility.csv
python3 -B plates.py "$CACHE" "$L21"
python3 -B finalsheet.py "$CACHE"
python3 -B guide.py
```

The original mass-reference visibility map results/finish.csv remains an input to the current scene for the lower assembly. It can be regenerated separately via `blender -t 7 -b -noaudio --factory-startup -P studio.py -- "$CACHE" "$L21" hero 1550 42 both` followed by saving CACHE/finish.csv. That legacy scene is superseded for visual review. The current scene applies S44 body materials downstream of the exact L22 studio geometry and shader definitions. The optional S09 comparison uses the 200 mm dimension in the earlier sheet and the same three-quarter direction. Camera elevation and changed body geometry preclude a pixel overlay. The two current views share an exact camera.

The included six-page PDF uses only the original current CAD projections. The reference comparison sheet and its source images are distributed separately for private review. No concept image was used to form the CAD or render the assembled product.
