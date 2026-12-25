# Mesh review for the Flashforge Creator 5 Pro

**Digital inspection only.** These files are not a complete printable robot. They represent 62 single-object candidates from prior slicer studies. No toolpaths, print commands, machine profiles or qualified production settings are supplied.

1. Find a part in [index.csv](index.csv) by its unique ID. The position column points to the one-based row in the [installed CAD register](../cad/parts.csv).
2. Use the exact archive and member listed. Each of the eight ZIP files holds a subset of the oriented 3MF objects. Each object represents one occurrence at millimetre scale. Preserve the orientation and handedness. The embedded S10 name is a legacy exporter label.
3. In a desktop viewer compare the oriented object with its installed solid. Use [the integrity and mesh check](../tools/check.py) to validate the SHA-256, item count, dimensions and transformed spans. The largest span difference is 0.019904 mm and largest volume difference is 0.083441%. These measures cannot prove local feature fidelity.
4. Treat every row as pending process qualification. A future process review must check per-tool clearance, fixtures, clips, docking, bed motion, purge, support removal, material shrinkage, holes, seams, inserts, deformation and retention. Review margins at or below 5 mm are a hold. Reassess the optical cup support recipe independently.

## Historical study conditions

The reference study used OrcaSlicer 2.5.4 offline with the Creator 5 Pro 0.4 mm nozzle profile, nominal 256 mm cube, textured PEI, 0.20 mm Standard @FF C5, Flashforge PETG Pro @FF C5P, T0, four walls, four top and bottom layers, 15% sparse fill and an 8 mm outer brim. Multiple filaments and a prime tower were outside the study.

- The 37 `std` labels indicate support off. The 25 `tree` labels indicate automatic tree support. **H9_LCD_cup** has an unverified historical support recipe. Treat that label as unresolved.
- The `up` field denotes the installed axis pointing upward. The cheek pair, inclined cap and upper arm require compound transforms stored in the meshes and reproduced in the check script.
- The geometric edge estimate subtracts the 8 mm brim from nominal XY clearance. Its minimum is 9.084 mm. The separate historical slicer edge minimum is 9.649 mm. Neither establishes clearance on a particular machine.
- The 62 historical entries sum to about 5.74 kg of feed and 165.5 machine hours before retries or overhead. These figures are neither installed mass nor a fresh slicing result.

The review column carries prior CAD comparison classes. Numeric-only or geometry-only classifications describe differences in earlier CAD serialization. Every selected mesh is hash-pinned. The current solid comparison checks spans and volume. No new slicing or physical validation was performed for this snapshot.
