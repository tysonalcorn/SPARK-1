# L25 verification and provenance

Original edits and catalog-bound engineering proxies only. Supplier geometry, proprietary drawings, manuals, credentials, public edits and operational software are excluded. This is a candidate for internal review. Preserve the original S46, G46, EE47 and head archives.

| Input | SHA-256 |
|---|---|
| Final L24 | a73fca1ec8e82d836b8e1b8a1d322f4b5fe50d1e98f7102de4f124d52d7a08ce |
| S46 final review | 50ab09e16fb7ea07fd7bc5bd7b1c1cf89c346f573ec328816a20307735d68d55 |
| S46-full.zip from G46 and S46 | 70772036e3aba338971540f8f2e038910d70fc0bcb636e705dd1d5c0b4af9fc8 |
| G46 frozen | 58b40cb753494d4b8cce69b0f10ccc24ce212d967f26e827e07586203b6ed4b3 |
| EE47 review with D | cb3734baf25949587e046c03c0b27e0b5b336dd5626fc36b0fca8c5243dd5e6a |
| EE47 A–C companion, context only | 4b0eca0f973f200567695fdd747481e982a161e74d56ec6ebc055a08f89a380b |
| R49L | 7b625b3feb84408ba6a485018b263c8afcd2e7e429342f771c6438bf2146603c |
| ZeroErr V3.49 download, excluded | a17206e08509d12f4a3ae604d2eafb54061268adab78d54c57073c1e8d7bf591 |

[Inputs](inputs.csv) verifies 29 extracted files. inputs.py records the original sibling source paths, including an equality check against the G46-embedded S46 and the EE47 archived data. It is unnecessary for standalone replay. Folders and archive names in that helper refer to original review locations. Use the included inputs directly.

Check the external manifest and extract the archive in an isolated directory. Use Python with CadQuery 2.7 and NumPy on Linux. First run `python3 -B verify.py`. It reads ordered BREP ZIPs, checks count and name uniqueness, reimports the five STEP kits, tests solid validity and volume, checks the retained mesh triangles and oriented STL digests, and verifies results. For inspection use `from core import unpack` then `unpack("alternative")`. The zip contains order.txt and assembly.brep in global millimeters. STEP kits contain overlapping alternative witnesses where explicitly identified.

In a separate working copy rebuild in this order. Use the reviewer supplied slicer with matching local profile hashes. Slicer and proprietary profile files are excluded.

    python3 -B panels.py
    python3 -B inspect25.py
    python3 -B capture.py
    python3 -B bend.py
    python3 -B screen.py
    python3 -B narrow.py
    python3 -B slice.py /path/to/OrcaSlicer-2.5.4
    python3 -B handoff.py
    python3 -B verify.py

The insertion and hem comparison CSVs with suffix rejected are historical controls. For those geometric screens only use the original Y aperture, 972.2 output and 960.2 skirt end with the hem aim at 959.6. Earlier rejected host comparisons had an unrelated far lower post name overlap. Only the local plate and section controls are cited. Final support names use post_h to avoid the retained receiver post1, checked in code. Reports are rebuildable numerical evidence. STEP timestamps and tessellation order may vary.

For the drawings use Blender 4.3 Cycles and Inkscape. The table display mesh archive is an original frozen material grouping from the CAD, with the inherited head and fresh covers. It does not regenerate automatically when editing geometry. coat.py shows the material split for new covers. Viewer uses non-pickle NPZ with verified hashes. Section only consumes its freshly generated local intermediate. All colors indicate finish intent. Render and mesh data give no load credit.

    blender -b -t 4 -P viewer.py
    python3 -B msect.py
    blender -b -t 5 -P section.py
    python3 -B draw.py
