# L23 reconstruction and provenance

Work in a clean local copy. Files with the same name are regenerated in place. Check the external manifest and archive SHA-256 before running anything. CadQuery 2.7, Python, NumPy, Pillow, SciPy, Blender 4.3.2 CPU Cycles, DejaVu Sans and an offline OrcaSlicer 2.5.4 installation were used. No printer or robot connection is needed. Do not load untrusted serialized data. Render caches are intentionally excluded. Generate your own caches only from verified sources. Geometry writes may change serialization or entity order across versions.

## Pinned engineering inputs

| Snapshot | SHA-256 |
|---|---|
| L22 review, source of unchanged upper geometry, prior style, power seat and tabletop | `9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb` |
| S44 engineering review | `5b68234932cc2e390193e97f962005e94a8d71c871726e8f0b0200230c398dc6` |
| G44 frozen arm studies | `c7546ed3c9a13aa1bebe99d61cd78bd3870eed482d89f5388d8a824566c8308a` |
| EE45 review | `535e6a62d65419dc3532c05a359675b60748874f2689ae38bfd697bd54362073` |
| S45 supplied staged arm and L22 host, mix45/arm.zip | `1b09a1a192b34878da7cc851a20be88fd18fb2962d40b6bcc570447fe27ae619` |
| S45 exact 2,065-solid comparison, mix45/joint.zip | `b62204d3262c0a17256b0520f5e95168b5c812062b4e3aaf031b062f19f9e0ad` |
| S45 common.py and kit.py study, kit.py digest | `ea4504ceee6f9bfbf8625bbbc8f1bb66d8159f380fcb3c181df1d69e0a19450c` |

S45 was coordinated at component level before any later system freeze. The new assembly retains 1,997 records of that exact 2,065-solid study. [Comparison](S45-reconcile.csv) finds 1,836 equal separate canonical BREP byte sequences. Measured bounds and volumes agree for the other 161. Those tests do not prove topological identity. Remove 68 earlier collar solids and insert 16 new ones. [806 close comparisons](draft-pairs.csv) cover added and changed records, including reciprocal checks. These are not exhaustive independent tests of all pairs or of every task posture.

Source is original project geometry and modeling code, including the S45 integration routines, G44 pose branches, S44 deposition audit and R47 cowl relief carried through reviewed snapshots. Commercial part names, dimensions, prices and links are specification references only. No supplier drawings, downloaded shapes, manual copies, upstream screenshot assets, slicer binaries, third-party profile content, generated G-code, private references or repository history are included. The provided script to check the slicer uses local, independently sourced profiles at the [recorded upstream URLs and checksums](profiles.csv).

## Replay

Check frozen output consistency first using `python3 -B verify.py`. Rebuild in a separate copy. The directory includes necessary S45, EE45 and G44 probes. The plotting cache has a separate dependency described below.

    python3 -B neck.py
    python3 -B finish.py
    python3 -B delta.py
    python3 -B access.py
    python3 -B paths.py branches
    python3 -B dogleg.py
    python3 -B egress.py
    python3 -B motion.py
    python3 -B brake.py
    python3 -B budget.py
    python3 -B combine.py
    python3 -B bridge.py
    python3 -B integrate.py
    python3 -B probe.py
    python3 -B fine.py
    python3 -B line.py
    python3 -B check.py
    python3 -B register.py

The G44 paths include six supplied parked, button, door, tray and plug snapshots plus four revised end-effector records. The 160 broad comparisons all clear. These are stationary discrete envelopes. The 188-row escape.csv from the slower optional escape.py adds checks on the unsuccessful delayed drop. The independently reproduced 156-row egress.csv covers a subset. Dogleg is a different 155-record movement. The 19 mm plug tests use simple rigid gauges.

For the offline slicer audit run `python3 -B slice.py /path/to/offline-slicer-folder` with the extracted Linux AppRun under squashfs-root, plus profile-N.json files corresponding to profiles.csv. Jobs are isolated and the temporary machine output is discarded. No print is sent.

For the images, use the exact L22 review archive in a sibling working directory SPARK-1-L22-review. Follow its own replay instructions to create joint.dat and studio.dat. The comparison also needs the corresponding s44-retire.csv. Use the included L23 scripts next.

    python3 -B zones45.py
    python3 -B compare.py mix45/joint.zip
    blender -b -t 8 -noaudio --factory-startup --python-exit-code 1 -P studio23.py -- detail detailopen neck neutral
    blender -b -t 8 -noaudio --factory-startup --python-exit-code 1 -P studio23.py -- glance
    blender -b -t 8 -noaudio --factory-startup --python-exit-code 1 -P studio23.py -- joint
    blender -b -t 8 -noaudio --factory-startup --python-exit-code 1 -P final45.py -- joint
    python3 -B figures.py Head
    python3 -B figures.py Assembly
    python3 -B figures.py Detail
    python3 -B plate45.py
    python3 -B bay45.py
    python3 -B verify.py

The final renderer reuses verified unchanged meshes, adds actual BREP tessellations for all changed details and replaces the obstructing early guard before assembly. Orthographic scale bars derive from camera extents. The L23 neutral and glance views share the optical pivot and the same lighting. No optical performance or powered state is inferred from material emission. The intermediate cover-only match uses the S44 host, independent of the final S45/G44 arm. The actual S45 ledge test uses the final assembly.
