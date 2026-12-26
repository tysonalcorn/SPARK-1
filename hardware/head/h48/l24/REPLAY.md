# Replay and provenance

The frozen results can be checked offline. Extract this package into its own directory, compare every file to the external SHA-256 manifest and use a working copy for reconstruction. Source files are original project CAD and engineering computations. All quantities refer to review poses. The same part can appear in multiple comparison files. Keep the existing public inventory and order map unchanged. No public push is proposed.

## Inputs and scope

[Parents](parents.csv) records the exact L23, final S45, G45 and EE46 archives plus locally verified direct inputs. [External audit](parents.py) checks them again with the files in their indicated sibling folders. The S45 joint archive inside the final S45 bundle is byte-identical to the original L23 host input. L23 already replaced the old shield with its own study. L24 applies one delta to the L23 draft, with the upstream S45 ledges, service fairing, real G44 arm and tray retained. Do not apply the G45 wheel change or use the separate L22 correspondence picture as geometry. EE46 is a numerical interface exercise only.

The two first-level CAD ZIPs contain order.txt and a BREP compound. All bodies are in global mm coordinates in the listed order. Use the supplied unpack function in core.py. Component STEP files are named in corresponding text order. [Readback](roundtrip.csv) checks all 70 solids across three files. [The 18 gauges](route24.txt) include a mutually exclusive full-diameter extension sensitivity. Do not include these in installed body counts, and do not count a partially depicted part twice in mass or cost. The complete carried L23 analytical head geometry and table grid have their own original design and physical qualifications outstanding.

## Checks

Python 3 with CadQuery 2.7 and NumPy. The mesh audit reads binary STL directly. Run these commands individually in order.

    python3 -B verify.py

Rebuild outputs in a working copy. Model generation uses no network or devices. The exact L23 source slices and EE46 numerical inputs are included. Template naming in neck.py retains old helper functions. Import the module only.

    python3 -B shield.py
    python3 -B stack.py
    python3 -B withdraw.py
    python3 -B adverse.py
    python3 -B sequence.py
    python3 -B side.py
    python3 -B probe.py
    python3 -B threshold.py
    python3 -B turns.py
    python3 -B budget.py
    python3 -B screen.py
    python3 -B orders.py
    python3 -B verify.py

Compare tabulated dimensions and counts. CAD file serialization, face order, timestamps and floating-point residuals can vary. The offline plate generation uses the named profile digests and a separate local R44 OrcaSlicer 2.5.4 installation. The profile data, software and G-code are excluded.

    python3 -B slice.py ../SPARK-R44-independent-review/slicer-local

The tables distinguish broad-phase pruning from actual close Boolean comparisons. [Sequence](sequence.csv) models early accessible hardware with the crown absent during cartridge fastening. The upper screw assembly is checked before mounting electronics. The 8 exceptional tool routes are retained for review. [Square-envelope side entry](side.csv) includes failed routes, with [round approaches](capsule.csv) and [short key](key.csv) as distinct cases. No positive-volume threshold proves a continuous sweep. The 1.6 mm centered test provides a deliberately adverse clearance bound separately from the fixed-height sample set. The shaft shoulder was moved 1 mm internally to contact the hub face at Z907. The final package rechecked that changed solid, its installed and gauge comparisons, mass and section. The remaining service, probe, exterior and angular evidence is unchanged by that buried shoulder.

## Render sources

The PNGs are orthographic Blender 4.3.2 CPU Cycles views with scale bars. No image generator, commercial render, supplier CAD, historic protected reference file, bundled font or manual is included. Each changed body uses an original CAD tessellation or cut section. Finish regions are nonstructural material boundaries. For identical styling rebuild the original local L22 and L23 view caches following those packages' replay files. Use verified sources only. Never load serialized caches from an untrusted origin. L22 supplies studio.dat, joint.dat and s44-retire.csv. L23 supplies delta-index.csv, obsolete.csv, delta.dat, S45.dat and final.dat. These large local caches are omitted. The installed models, changed parts, frame renders and plates are available without them. Pillow, SciPy and local DejaVu Sans support plate layout.

    python3 -B mesh.py
    blender -b -t 8 -noaudio --factory-startup --python-exit-code 1 -P studio.py -- joint
    blender -b -t 8 -noaudio --factory-startup --python-exit-code 1 -P studio.py -- glance
    python3 -B plates.py Assembly
    python3 -B plates.py Service
    python3 -B plates.py Table

The section uses only the central longitudinal stack, cropped to the joint and cut just beyond Y0. The upper panels are deliberately absent in the labelled service pose. The unpowered tabletop view rotates the original gimbal meshes to an illustrative corner pose. The closed vehicle view keeps the optical head neutral. Wiring beyond gauges, light distribution, rolling behavior, a powered scan and proof fixtures are not claimed.
