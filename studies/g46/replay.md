# Reproduction and review

G46 provides MIT original parametric Python, flat STEP for inspection, and OpenCascade BREP plus ordered CSV for larger assemblies. All geometry units are mm. Numeric values are scenario outputs. Every result and BOM comparison is held with release=0.

## Fast path

From the directory containing this file, run `python -B audit.py` with CadQuery 2.7.0, NumPy 2.3.5 and SciPy 1.17.0 available. This uses the delivered geometry without external data or network access. The [45 checks](results/qa.csv) include seven principal STEP reimports and the full option BREP count. Compare volumes as a sum over individual solids. Integrating a whole compound in one approximation can differ markedly for separate thin shells. The check includes expected failures. Passing means the known blockers reproduced.

- [Option](results/option.brep) and [index](results/option.csv) are authoritative for the 90 mm shoulder with exact S46 closure, G46 jaws and final L24 rotor. 2,039 bodies. The four-module drive battery is a separate comparison. [Input snapshot](input/S46-full.zip) has 2,035 bodies before the shoulder replacement. It is the local S46 working version with SHA-256 `70772036e3aba338971540f8f2e038910d70fc0bcb636e705dd1d5c0b4af9fc8`. Its powered model requires other components and qualification.
- [Preflight](results/parked.brep) is the earlier 2,034-body EE46 and provisional L24 calculation with the production-intent original upper trim replaced later by S46. Use only for tracing [guard motion](results/sweep.csv), [lower tools](results/installed.csv) and the [original envelope](results/bay_fit.csv). The 2,010-body intermediate matches the input for EE46A by CSV SHA-256 `7f0441f230c1c3a5278d111713941fdd6b3a0986932780be56cf6421f9e06c9b`.
- [Synchronized checks](results/synchronized.csv) and [rack checks](results/rack_fit.csv) evaluate actual S46 neighbors. The second shelf option is a separate module. [Driver gauges](results/keys90.brep) check axial access. Thread forms, cable lobes, joints and bearings use dimensioned proxies, not vendor solids.
- The L24 provisional snapshot retained in input/joint.zip has digest 20fe0455… and [centres](input/L24centres.csv) 2d646859…. Final L24 joint digest `04184dc9c54ccff3357e81e1288eb95106be9449d3edb7e30a4e44885482bbed` supplies the corrected S46 rotor. The centers ledger changed solely at the rotor. This is +3.685257 g, included once. [Shell change](input/shell-mass.csv) is S46’s signed replacement list with the release field added. [Power input](input/g46_energy.csv) comes from EE46A e751afed… with table SHA-256 `5a3ccf6bf3e81e3e488aa5e35336193ee1c28cf3f280edaf854fea73ab0ae10b`.

## Parametric rebuild

The standalone new geometry scripts read local BREP tables. Use a disposable working copy. For all earlier input stages, provide the original project-only study archives with names and SHA-256 in [core.py](core.py) in a separate folder. Include input/joint.zip in that folder and copy input/L24centres.csv to centres.csv. The separate archives are required to regenerate prior inputs. Never substitute another revision or treat a missing archive as a successful verification.

Run `python -B SCRIPT.py PATH_TO_INPUTS` in this order.

1. core, carrier, fit, handling, shoulder, root, merge.
2. balance, physics, sync, bay, rack, totals. For a fresh bay reconstruction remove only the local cached bay_zone.brep in a disposable copy first. It is otherwise reused. Run sync before rack to use the exact S46 alternate_floor subset.
3. plate, audit. The optional image script additionally needs g++, Pillow, DejaVu fonts and the original L22 local raster helper from the referenced archive. Colors and orthographic cuts are for readability. All other mechanical work runs without that renderer.

CSV bounds use xmin ymin zmin xmax ymax zmax. BREP solids and CSV identities share order. The source indexes and drawings are independently auditable. OpenCascade Boolean clearances use conservative axis-aligned bounding box pruning and positive intersection volumes greater than 0.00001 mm³. Zero penetration includes tangent seats and is not a dimensional tolerance. Sampled motion is not continuous clearance except for explicitly swept prism checks. All scripts are offline studies.

## Independent review queue

1. Re-import the 44-part conversion, verify actual 90 mm mounting face indexing, tapped depths, body angular orientation, cable exit, remaining wall thickness around face screws, bearing loads and combined deployment. Measure clearance under worst dimensional stack independent of nominal Boolean results.
2. Resolve whether C30 attachment and tie stiffness prevent joint slip. Apply vertical and lateral forces together and one missing wheel, then independently remove one backup or support. Include asymmetric floor compression and yaw. Do not infer mobile release from the static hull.
3. Verify H20 service and arm sweeps against the saddle alternative with actual terminal covers, both W9 flashes, yaw cases and body opening paths. Check whether any regulated 48 V drive pack passes voltage as well as available energy. Positive hold-down and conditional 20 kg bay replacement are mandatory decisions.
4. Check clipped rear plates, captive guard tabs and angular extraction with the true line and fixture envelope. Reproduce the two 0.5 mm binds. Do not assume an operator can support an assembly before the support has been proven.

No part of these checks authorizes procurement, shop work, activation, route trials or release.
