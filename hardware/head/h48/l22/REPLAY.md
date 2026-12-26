# Reproducing the study

Use a fresh private directory. Check the supplied external file manifest first. No network, vendor CAD or project history is needed. The numbered ZIPs inside the package contain a CadQuery/OCC assembly BREP and an ordered text index. The primary engineering assemblies have no visual effect applied. Only finish.step and the color-mask assemblies split surfaces by finish.

The environment used Python 3, CadQuery 2.7, NumPy, SciPy, Pillow, a C++17 compiler, DejaVu Sans, and Blender 4.3.2 CPU Cycles. Use a working copy. Geometry rebuilds overwrite generated outputs, and BREP, STEP, mesh and image byte order can vary by version. Raw caches and logs are excluded. Do not load untrusted serialized mesh caches. Recreate them from these scripts in a clean directory.

    python3 -B verify.py
    python3 -B mounts.py
    python3 -B cable.py
    python3 -B access.py
    python3 -B sweep.py
    python3 -B interface.py
    python3 -B loads.py
    python3 -B centres.py
    python3 -B dwell.py
    python3 -B delta.py
    python3 -B select44.py
    python3 -B finish.py
    python3 -B joint.py
    python3 -B match.py
    python3 -B scene.py
    python3 -B verify.py

For the drawings run the following after scene.py and joint.py create studio.dat and joint.dat locally. Use the supplied Python files with Blender's system Python support for NumPy. The flat study images in views.py deliberately show analysis reserves.

    python3 -B views.py
    blender -b -t 8 -noaudio --factory-startup --python-exit-code 1 -P studio.py -- detail detailopen eye cheek
    blender -b -t 6 -noaudio --factory-startup --python-exit-code 1 -P studio.py -- joint
    python3 -B plates.py Head
    python3 -B plates.py Assembly
    python3 -B optics.py

The annotated review images use Cycles path tracing, spatial integration of the radiance samples, orthographic scale bars and typeset labels. No reference image is used as texture or composited into the result. The eye visualization models a mean amber diffuser state. The clear shield uses an illustrative transparent shader. Do not infer transmittance, illumination uniformity or sensor performance from this renderer.

## Source lineage and scope

All included geometry is original project work. Supplier pages are linked for published dimensional and tariff comparisons only. These SHA-256 digests identify prior evidence packages. The former private code repository is not required for replay.

| Source | Digest | Included records |
|---|---|---|
| L21 | de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86 | L21 integration and desk BREP, mass, geometry colors, project rasterizer, trade table |
| S43 | 94911cacd9a7b1d2027795a913846b2deddafdb30c5b169dba3c88804083cc8f | paired ID and zone index, route checks and retained 1,247 lower parts |
| S43 direct seat | 1311fa285391f181fc99232c5a265f3550c0624326b6b6af9c59c17470f2d44d | ownership ledger for exact removal |
| G43 | ac8ea8e0e717e01f552190f4a90d2317de55952029eaefe1f9ec0bf8b71cbfcd | Hermes sensitivity comparison |
| EE43 | ff3777b0500dd7bb2b40d995f6ae8af771b0be5f62dca42b52302f97fc488cce | Project-generated two-body pack gauge |
| R47 | 430c8556d14f3f60699d2321679761f20c7f79611df474bffabd7f3286c02811 | Decorated split cowl STEP |
| EE44 | 96e95b665e89e71b0fbdd637da76c03a51a22950ce49ada5db1825ebdaf15fd1 | Yaw heat and dwell reference |
| S44 stage | 407797fbf32da0b07ecf6b32f61e780e889b5ffc260cf5f650118dcf999e7e74 | Original model.py with a locally bound base.py reader. The plain cowl in s44-new.csv appears only at this intermediate step. |
| S44 decorated | d11f8dbee9f59a50c4d3f37097820bd0d87406d296ae66b315c7e488ea1cad23 | Check against the decorated model's s44-final.csv. Bounds and volumes compared in coordination.csv. |

The S44 study snapshot is identified by its actual model and table hashes. It is independent from any later issue. No rehosted manual, supplier artwork, unreviewed footprint, credentials or private thread links are required. The original project license governs project code.

## How to read the evidence

* Read [mass](mass.csv) by scope. Common appears **once** per alternative. Vehicle adds vehicle, vehicle rotating and body posts. Bench adds bench, plus the separate site workholding. [delta.csv](delta.csv) partitions every mapped mass record exactly once. Its remaining unpriced rows mark scope still to be designed. Never add the brief bill to the root BOM. Prior electronics carry, reserve volumes and subfeatures do not become extra orders.
* Shared fastener references total USD 1.62. Bench-specific references total USD 216.06 including the USD 212 grid and example foundation screws. Vehicle-specific fasteners are USD 3.14. The VUU regional listing is IDR 3,599,900 and the motor-only comparison CHF 754.13 net. No cross-currency total is valid. Labor, machined blanks, drive electronics, wiring, brake, precision assembly, tax, freight, validation and all unpriced lines remain open. S44 trim, chassis and battery belong to systems. No complete-head cost claim.
* Positive results in access, bay, wire-check and clearance are preserved failures or deliberately conservative gauges. The assembly is never judged from a single Boolean. Inspect the face, annulus and sequence definitions in the scripts. The adaptive 132-zone STEP reimport pairs bounding boxes and volume by a one-to-one minimum cost assignment. It is not a metrology certificate.
* A future mechanical qualification would need controlled versions of actual supplier drawings, positive supports and containment, verified full-tolerance interfaces and a physical test plan approved independently. These files do not constitute manufacturing drawings, slicer approvals or a powered test procedure.
