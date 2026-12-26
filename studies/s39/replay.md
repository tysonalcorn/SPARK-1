# Reproducing the checks

These original MIT project studies contain analytical CAD, original SPARK-1 geometry, digital inspection data and drawings. No supplier solid, protected manual, slicer profile, firmware or machine job is included. Product names, identifiers, dimensions and cost comparisons are attributed in the linked source tables. All studies are hardware analysis only.

## Review the included files

Use a disposable copy. Run from this directory with Python 3.12, CadQuery 2.7.0, NumPy, Pillow and DejaVu Sans. The original validation used single-thread OCCT Boolean operations. The drawings use original Z-buffer projection. STEP and BREP exchange dates and kernel serializations may differ across runs. Review the delivered file hashes separately from numerical replay.

```sh
python3 -B verify.py --readback
```

The flag checks the released-for-review archives against ordered bounds. It also checks the 42 changed BREP bodies against the full parked model. STEP validity, bounds and volume differences were measured during the build in [the stand table](results/Fixture39-step.csv) and [the change table](results/change-set-step.csv). The complete [vehicle](results/parked.zip) is a BREP assembled in [CSV order](results/combined.csv). Open its assembly.brep in an OCCT-compatible viewer. There is no attribution of a complete product STEP to a manufacturer.

## Regenerate the independent stand

The included seed contains 62 original S38b solids. The launcher selects them by id for this stand. It recreates the stand without requiring the upstream vehicle archives. The seed supplies matched section, clip, panel and controller references. It does not contain the entire predecessor. Leave [basis.csv](results/basis.csv) in place.

```sh
mkdir -p preview
python3 -B frame.py seed
python3 -B ledger.py
python3 -B mesh.py
python3 -B views.py preview
python3 -B details.py preview
```

The [mesh archive](results/skin.zip) uses binary STL interpreted as millimetres, centered on 256 × 256 with the chosen side up. The script checks positive signed volume, nondegenerate triangles, opposing directed edges and volume within 0.5% of the solid. Smallest bounding margin after an 8 mm brim is 15.725. Highest panel is 168.66. Thin edges, major overhangs, bed contact and deflection need independent review. Use a matched Flashforge Creator 5 Pro profile to evaluate actual supports, islands, PETG settings, wall paths, purge needs, tool assignment, travel and clearance before any physical decision. No slicing or printing is claimed for these ten files.

## Full engineering replay

Previous studies are separate review inputs, not branch dependencies of the public main. Point each variable below to the corresponding extracted directory. The selected G39 archive includes the R42 correction. Do not use an earlier G39 guide. [Input digests](results/inputs.csv) bind numerical references to their exact originals.

| Input | Scope |
|---|---|
| S38 | S38b results. Fixed38.zip SHA256 b18a3c9ff0a009982ceebab67d4fe868433f578750303fe4fd9400860a87c0e5. Review archive bb9b51c0c3672c3df9581136bdc04dece7d44818910831726331b2d3b68c7ad1. |
| G39 | Mechanical results in G39-frozen.zip SHA256 42e6baf082136105d88284d64871040759668a11fcc31b1413978e553d92ed0d. The forward39 part named saddle replaces the initial saddle, with jaws present only for service checks. |
| L16 | Directory containing hardware.csv and fixture.brep from L16-review.zip SHA256 ef5fab1dbad85d3ef0a6ce71318f9cc19c4032e3460101cd5fd793dcc5bf8743. |
| EE38 | Station directory in EE38-candidate.zip SHA256 f9d32818edf2048da5061e0e51d02e556d6aade0bb90fd9f072eaeaa8f018359. Used as an overlay. |
| EE39 | Power and interface comparisons in EE39-candidate.zip SHA256 c0a898e3c4b173583344c2ce939aabbc754a74e7858738de718ebdf19232f908. Its alternate shifted lug is excluded. Controller review uses the same Fixture39.zip SHA256 d209aa0540fd6ffa52e4fbb190ea6e7e078b9083a08b755c0f418f4128bf8deb and parts.csv SHA256 34dcdeb3bf10a65bd1359d0b990de535a200d823066ef150dc71c9ea29e55a40. |

```sh
python3 -B core.py "$S38" preview
python3 -B frame.py preview
python3 -B access.py preview
python3 -B order.py preview
python3 -B interfaces.py preview "$G39" "$L16" "$EE38" "$S38"
python3 -B ledger.py
python3 -B mesh.py
python3 -B views.py preview
python3 -B details.py preview
python3 -B verify.py --readback
```

No live connector, camera, USB or electrical operation is required. The BREP solids count includes commercial dimensional references. The stand archive is completely independent of the large vehicle in use and load rating.

## Interpreting expected counterexamples

[The seat run](results/seat.csv) covers 54,615 unique unordered body pairs plus 48 tab and cover tool gauges. Bounding boxes cull distant pairs. Across both groups 797 candidates required geometry intersections. Results store positive solid overlap above 0.00001 mm³. Tangency, false-zero booleans and small margins demand separate checking. [Access](results/access.csv) includes intentionally obstructed controls. Four hundred four records include 41 blocked probes. The [corrected order](results/order.csv) contains 136 comparisons. Its 16 failures are all deliberate 0.35 mm registration challenges. The M4 stud has zero geometric margin at 0.30. The 127 [interface checks](results/interface.csv) contain 21 positive overlaps including intentionally intersecting unmachined portal material, unsupported edge stations and blocked late removal. Read each stage rather than treating the pass fraction as reliability.

Independent review should replay the detached angular fasteners with actual recess and grip, verify the slide-in nut sequence and moving driver hand envelopes, test actual thread diameters against the three nominal head families, inspect the split insertion at extreme corner tolerances and evaluate catch support with a lost stop. The electrical route must move out of the withdrawal stroke under controlled isolation. Physical release requires a separate signed review of structure, restraint, fasteners, materials, protected power, tolerances and service order.
