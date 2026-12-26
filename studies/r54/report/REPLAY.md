# R54 replay and scope

Original project research. Mechanical coordinates use millimetres. All runs were offline with Python 3.12, CadQuery 2.7 and NumPy. No application, equipment control or fabrication job is included. Allow a few minutes for the CAD reads. Keep assertions enabled.

## Reduced publication candidate

From `studies/r54/report` run the following in a review environment with the dependencies above.

```
python3 -B systems.py
python3 -B transfer.py
python3 -B ../derived/drive/check.py
python3 -B ../derived/head/check.py
python3 -B energy.py
python3 -B cross.py
```

Compare with the correspondingly named .txt files here. The drive and head checks use the alternate loaders above. Head case mass differs at the twelfth decimal of a gram from STEP to native conversion. Allow normal CAD roundoff. cross.py reads the archived mass from head.txt. The historical skin comparison in systems.py runs only with the previously frozen S48 input. Its result is retained in systems.txt. Verify the current 2,208 entries directly with native/order.csv and native/parts.csv. The two analysis bodies must stay excluded from fitted illustrations and material counts.

## Frozen archive replay

For reviewers with the original project archives, place this directory as `report` next to four directories named `S49F`, `G50`, `EE51` and `L28`, each with its original ZIP contents extracted at the root. Do not add adjacent native or derived directories in this mode. Original member paths and digests are in the review archive inputs.csv or the publication candidate's scope.csv. Run systems.py, transfer.py, drive.py, head.py, energy.py and cross.py in report. The optional native.py exporter requires the exact original S49F source and writes to a separate candidate directory. Its output is already provided in the reduced candidate. Only use the exporter in a fresh scratch workspace.

Complete historical archives include alternate designs, render dependencies and private review context that are deliberately omitted from the publication candidate. No attempt to obtain them is needed for the reduced public replays. The original engineering generators under study directories are excerpts of the broader workflow provided for methods inspection. Use the six commands above, not the partial historical generation chain. PDF review is local inspection evidence only.
