# Reproducing G41

This directory is self-contained for reading results and validating the delivered files. Regenerating the fixture studies also needs the ordered, unchanged S41 and L19 peer studies in the input table. No legacy CAD, proprietary sources or external supplier model is required.

Run from this directory under Python 3.12 with assertions enabled. Validation used Python 3.12.16, NumPy 2.3.5, CadQuery 2.7.0 and Matplotlib for the diagram.

```sh
python -B verify.py
python -B verify.py --readback
```

The first command uses only the standard library. The second also imports all four STEP and BREP pairs, checks ordered counts, individual validity, volume within 0.010 mm³ and bounds within 0.002 mm. Separate archive and manifest checks are required for byte identity. The 36 result tables contain 10,862 data rows including inputs and summaries, not 10,862 independent tests. Empty fields mean inapplicable or infeasible, never zero cost. Negative controls and all release flags are checked.

## Pinned geometry inputs

| Input relative to peer package | SHA-256 |
|---|---|
| S41 studies/s39/core.py | 600bb7a5bc7e57c0a7b8c5a0bf1ac3ce7ca5f6908c95b0868200c808be630bf1 |
| S41 studies/s39/results/parts.csv | 34dcdeb3bf10a65bd1359d0b990de535a200d823066ef150dc71c9ea29e55a40 |
| S41 studies/s39/results/Fixture39.zip | d209aa0540fd6ffa52e4fbb190ea6e7e078b9083a08b755c0f418f4128bf8deb |
| S41 studies/s41/results/tower.csv | fb551b281f560124e77376ff85abbc3edd4a2a54cc51b368f00352b073709430 |
| S41 studies/s41/results/tower.zip | defd52fad5092654bc9c91c4a37a15aab9c7bd2fa6d0b99453cedb453d30f329 |
| L19 integrated.zip | 4d9c4e8b2eb78cab5b657fd78bc69a706f3c643d47221206f41c01bbbb7291ad |
| L19 G41-trial.zip | d8fee88115031dc967bc014780424be96281e2d09162e7da9d04eea3da3e76c0 |
| L19 G41-installed.csv | 0377efc430da6770e628b7f3d89b6b860b890caa9aefe20b10cfda7248ab798d |

## Regeneration

Use a disposable copy with its results directory present. Set S39 to the S41 package's studies/s39 directory and TOWER to studies/s41/results. Set HEAD to the directory containing L19's three files. All three must be absolute paths. The programs overwrite only study outputs in the current copy. The original exchange archive is authoritative for peer matching.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B fixture.py "$S39" "$TOWER"
python -B sequence.py "$S39" "$TOWER"
python -B peer.py "$S39" "$TOWER" "$HEAD/integrated.zip"
python -B aperture.py "$S39" "$TOWER" "$HEAD/integrated.zip"
python -B foot.py "$S39" "$TOWER" "$HEAD"
python -B anchorage.py
python -B mobility.py
python -B diagram.py "$TOWER"
python -B verify.py --readback --regenerated
```

Anchorage imports loads and regenerates its tables. The clearance engine excludes exact face-only contact, then sums Boolean intersection volumes above 0.00001 mm³. Rows report one moving item against the candidate set and can have multiple hits. Swept boxes cover specified translational corridors only. Finite steps, offsets, single-axis changes and ideal rigid geometry cannot certify continuous multi-axis tolerance, accessibility, strength or handling. Regenerated STEP headers may change, so the regenerated option disables only the exact distributed Cradle ZIP digest comparison. Confirm geometry and compare the data rows. Preserve the distributed archives unchanged.

The drive calculations and fixture reviews are separate. None of the bench material enters the vehicle mass or cost. The [inventory](comparison.csv) records only excluded comparison rows. All commercial references are dated observations, with unknown costs explicitly unpriced.
