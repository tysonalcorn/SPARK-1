# G50 parked comparison on S49F

Digital research only. The fixed rear axle remains on hold. No fabrication, handling, charging or powered motion approval.

The three ASCII Open CASCADE assemblies contain only changed geometry at vehicle coordinates in mm. Axles has 106 occurrences, retention has 34 and the electrical bay has 40. All 180 were reimported and checked against the original parked G50 comparison. These are project geometry and interface gauges, without supplier CAD.

Start from the 2,208 entries in `../../native/order.csv`. Apply `delta.csv` by part ID. Remove 43, rename four without changing geometry, replace ten and add 170. Each stored solid index is zero based in CadQuery traversal order. The result contains 2,335 solids in the order of `../../G50/studies/g50/results/alternate.csv`. The yaw variant is a mass sensitivity only.

From the R54 report directory run `python3 ../derived/drive/check.py` with CadQuery and NumPy. The loader uses the native groups and this delta in memory. It replays the geometric probes and calls the original numerical checks in `drive.py`. The output matched `drive.txt` byte for byte on the review environment.

G50 source `alternate.brep` SHA-256 was `b4b8392a07bff7005bfd6aae4b8c2f27fc668fb10a5679042785be4cc585acb3`. The delta preserves the model for analysis. Regrouping changes BREP serialization. Where individual serializations differed, the comparison used matching counts of faces, edges and vertices, bounds and centers within 0.000001 mm, and areas and volumes within 1e-8 times the larger of one or the reference magnitude. This test does not establish machining accuracy or identity of every surface.
