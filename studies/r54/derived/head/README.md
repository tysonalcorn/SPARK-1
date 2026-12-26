# L28 head checks on original geometry

These are digital studies only. No clearance for fabrication, lifting, power or motion. Use the original L28 CSVs supplied with R54. From the R54 report folder, run `python3 -B ../derived/head/check.py` with CadQuery 2.7.

The five ASCII Open CASCADE files use millimetres in the original coordinate frame. Each included part is a complete solid. In parts.csv, source_index and proof_index are zero-based solid indices in the original assembly and the proof geometry respectively. A blank proof_index means that part was excluded from this test. Printed assembly counts refer to the original ID lists.

| File | Included solids | Original and purpose |
|---|---:|---|
| inert.brep | 20 of 48 | Fixed seat, roof, ties, pipes, ledge and lips for tool and contact checks |
| locked.brep | 5 of 102 | Locked ledge and four lips |
| limited.brep | 5 of 102 | Limited-travel ledge and four lips |
| carrier.brep | 102 of 102 | Original unchanged native assembly for checking side approaches against every retained solid |
| case-lift.brep | 1 | Standalone conversion from case-lift.step for local replacement in carrier |

The extracted parts were matched by order, validity, centroid and volume to the original assemblies. All checks from the archived script are retained. In the recorded CadQuery 2.7 replay, the only output difference was STEP to BREP roundoff in the case mass increment, 10.14111383911855 g versus 10.141113839117606 g. Neither result implies mass precision beyond the input geometry and assumed density. The port test checks short rigid gauges only.
