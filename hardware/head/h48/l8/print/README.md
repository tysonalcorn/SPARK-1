# L8 · Ten head inspection plates

**Geometry comparison only.** The [ten STL meshes](L8-oriented.zip) describe one nominal inspection set for the alternative [C7B head](../native/C7B.zip). No printer commands, profiles, inserts, electronics, tool assemblies or manufacturing release are included. Each mesh occupies the center of its own 256 mm cube at millimetre scale. Overlaying the ten objects on one bed would produce collisions.

## Compare with the parked S30 robot

The [S30 occurrence register](../../../../../cad/parts.csv) contains 776 L3 parts across both the head and the shell. The [S30 print index](../../../../../print/index.csv) includes 19 of them. Use the [cross-reference](s30.csv) to identify those rows before comparing alternatives. Eight IDs disappear in C7B. Ten have the same oriented native triangles under the export settings below. The H9_S04_visor has 16,558 triangles in each export but the vertex comparison differs. Both directional solid differences round to 0.00000000 mm³ in Open CASCADE. Retain the mesh discrepancy as a review item. Keep all 19 historical print rows separate. The ten C7B inspection objects are a selected subset with a different scope. Adding the two sets of times or masses would misstate the comparison.

## Regenerate and check

Use Python 3.12, CadQuery 2.7.0, cadquery-ocp 7.8.1.1.post1, NumPy 2.3.5 and SciPy 1.17.0 for the recorded results. Run in this directory. The first check uses the C7B solid archive and local tables. The second additionally reads the parked S30 solid and mesh archives at repository root. Neither runs a slicer.

```sh
OPENBLAS_NUM_THREADS=1 python3 -Bu build.py
OPENBLAS_NUM_THREADS=1 python3 -Bu s30.py
```

The default checks use temporary exports. In a scratch copy, adding `--write` to the first command replaces L8-oriented.zip and bindings.csv. Adding it to the second replaces s30.csv. Compression libraries can change ZIP bytes. Compare individual member hashes.

[Bindings](bindings.csv) use the one-based position in installed.txt. Multiply a column of installed XYZ coordinates by the row-major rotation matrix and add the translation in mm. Cheek parts first rotate -46° about Z. The badge then rotates -90° about Y, the optical cup uses +90° about Y and the lid flips 180° about X. XY extents center on (128, 128), minimum Z is zero. Native tessellation uses absolute 0.026 mm tolerance, 0.09 rad angular tolerance and single-precision STL vertices.

Each of the ten validated native solids produces one connected mesh with positive volume, paired opposing edges, forward normals, no zero-area facet and less than 0.1% volume discrepancy. Eight exports match the earlier trial input bytes. The blind panel and S5 upper segment differ in serialization. All ten have identical oriented vertex triples to the trial inputs after sorting by cyclic vertex order without reversing winding. That comparison was made during package preparation. The included verifier reproduces current C7B exports and checks the packaged meshes. [S30 comparison](s30.py) separately checks the published plate hashes and compares the two installed CAD meshes in their world coordinates.

## Earlier offline estimates

[Jobs](jobs.csv) are project records for OrcaSlicer 2.5.4, Creator 5 Pro, 0.4 mm nozzle, Generic PETG at 1.27 g/cm³, 0.20 mm Standard, four walls, four top and bottom layers, 15% grid, 8 mm outer brim and automatic tree supports. These differ from the S30 study. **29.293 h and 820.864 g** cover one set before setup, retries and other head parts. That includes 592.497 g of parts, 222.076 g of support, 5.987 g of brim and about 0.305 g of other extrusion. Keep the ten solids' 686.805 g installed allocation pending actual weighing.

The nominal XY edge less 8 mm brim reaches a minimum of 30.317 mm. The historical path edge minimum is 32.795 mm and minimum prime-line center gap is 38.6388 mm. Eight jobs require support review. Two have path evidence only. Endpoint counts in interface_watch identify nearby support. A zero count cannot rule out crossing segments, bead width or trapped material.

## Hold points

| Part group | Conditions before any build decision |
|---|---|
| C7 blind panel and badge | Inspect the Ø28 recess, including 25 interface endpoints near the 2 mm web. Require a clear seat, retained bars, intact floor and complete support removal. Replace Ø3.6 occupied insert gauges with qualified Ø3.2 pilots. Check 4.5 mm receiver depth, 4.1 mm pickup depth, at least 1.30 mm receiver ligament and 0.90 mm remaining pickup floor. Re-slice any production changes. |
| P6 cup and E5 fascia | Gauge Ø3.8 and Ø4.2 seats, 1.15 mm web, clamp recesses, aperture and shutter clearance. The 0.15 mm taper is below one layer. Check alignment and light exclusion on a separate coupon. |
| R5 panels, S5 segments and lid | Inspect tab undersides, radial insert access, register, nominal 0.4 mm seam, halo seat, lid grille and fan seal. Reject trapped support, sag or material damage. |
| H9 antenna riser | Check both horizontal Ø4 capture bores at Y -44 and -32, Z1004 after conditioning. The antenna drive and eye remain workshop items. |
| Complete set | Verify real nozzle, docking, rods, clips, purge and startup clearances independently. Check shrinkage, load, insert creep and fragment containment. Leave the robot isolated, restrained and closed. |
