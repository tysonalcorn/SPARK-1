# Independent review instructions

Original mechanical study with no vendor CAD. Digital comparisons only. All CSV rows have release set to 0. All order comparisons are excluded. No main or procurement register changes are part of this archive.

### What to inspect first

1. Use [the parked body](results/vehicle.brep) and [its order](results/vehicle.csv). The BREP is an ordered compound of 2,138 occurrences in millimeters. Pair solids with CSV IDs in file order. The package retains dummy and exclusion volumes. Do not order from a solid count. The inspection drawings omit the transparent eye cover from opaque shading and D24 from visualization. The physical guard and controller reservation remain in the assembly.
2. [hardware.step](results/hardware.step) and [covers.step](results/covers.step) are installed replacements with 140 and 18 solids. [keeper.step](results/keeper.step) contains 12 solids including the two revised full cheeks. The signed change retires 164 bay IDs, keeps 1,974 entries, overrides six wall and axle entries and adds six keeper and M6 entries. The unchanged overall count is coincidental. Main cost and quantity history remains separate.
3. [receiver.step](results/receiver.step) is a separate workshop fit gauge. [locator.step](results/locator.step), [pilot.step](results/pilot.step) and [deep.step](results/deep.step) are competing or optional replacements. Never load those over their originals as additional solids. [The comparison map](results/comparison_map.csv) assigns all 221 exported STEP occurrences to 46 alternative or reference groups in [delta.csv](delta.csv). Installed hardware, options, terminal allowances and fixtures are not additive purchases. Historical component prices are before shipping, tax, protection, supports and labor. TBD is unknown. The new drillings, formed surfaces, wings, collars, material certification, fixtures and bearing seats need qualified shop review. There is no new complete cost.
4. The stand-alone study is inspectable without external sources. To regenerate from prior stages, supply the following original project archives under their literal filenames in a separate directory. The script checks digests before opening. The S47 geometry and three EE48 tables are already embedded in the input directory alongside the [mission table](input/mission.csv). No external solver or electric vehicle software is operated.

| Input | SHA-256 |
|---|---|
| SPARK-1-G47-frozen.zip | b74b5a1e2d95667f8cac7e171d08bb09d81f93a345d957371547123f280e2915 |
| SPARK-1-G46-frozen.zip | 58b40cb753494d4b8cce69b0f10ccc24ce212d967f26e827e07586203b6ed4b3 |
| SPARK-1-S46-review.zip | 50ab09e16fb7ea07fd7bc5bd7b1c1cf89c346f573ec328816a20307735d68d55 |
| SPARK-1-L22-review.zip, rendering only | 9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb |
| S47-narrow.zip | 98eaa3168f8279a20d068a747f8696c7256e8a1817c3ca65cd68586d25fd1476 |
| SPARK-1-EE48-review.zip, table origin | 47e443690fbf4b4bb3b1bf93bdedaec45ce0e0011642b6ffd0aaafae6e4b024c |

### Reproduction

Run from an expendable copy of this directory. Use Python, CadQuery 2.7.0 / OCP 7.8.1.1.post1, SciPy 1.17.0, NumPy 2.3.5, Pillow 13.0.0. Set SOURCE to the directory containing the external original archives. Use a fresh output directory. The register writes its comparison register in the current study directory. All other runs below target the supplied results path. The final optional step needs g++ with C++17 and DejaVu Sans. It uses the L22 original rasterizer and only the locally generated mesh cache. Do not load an untrusted cache.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
mkdir replay
for unit in core hardware cowls capture stronger prepare merge pilot hull route service whole locator loads bound adverse deviation rotor skin audit register
do
  python -B "$unit.py" "$SOURCE" replay
done
python -B verify_tables.py replay
python -B view.py "$SOURCE" replay
```

For a faster independent STEP and inventory audit run `python -B audit.py "$SOURCE" results` on a working copy. It checks STEP solid validity and total volume against the ordered geometry lists, the complete occurrence replacement set, the four late tool obstructions, 140 service positions, 96 transfer cases, 72 successful stack combinations and the retained pull-through witness. [qa.csv](results/qa.csv) records the seven reimports. Compare numerically. STEP headers, triangle order and raster output can vary. The two USB index studies leave the original parked state unchanged. The new 115-body index option comprises 113 equal-name arm substitutions plus a two-sector motor proxy. Remove the combined G46_HJ2_90 before overlaying the sectors, with no mass added. Temporary remain.brep and preview.cache are intentionally excluded. The two rejected CSVs are archived failure evidence from earlier development variants, outside the replay sequence.

### Scope of comparisons

The bay analysis first restricts fixed bodies by the actual module region. Bounding boxes choose near pairs, then BREP common volume above 0.00001 mm³ flags overlap. The service sweep checks sampled transverse translations. [underbody.csv](results/underbody.csv) separately compares 46 receiver and draw stages with the 1,846 remaining occurrences outside the localized assembly, including posts near floor level. None become a bounding-box neighbor. [receiver_whole.csv](results/receiver_whole.csv) includes the 14 internal dock checks. This does not certify continuous motion, wiring, handling, fingers, guard flexibility, zero-volume contact, tolerances or old-to-old part intersections. Tool and shock limits in [ASSEMBLY.md](ASSEMBLY.md) and [LIMITS.md](LIMITS.md) govern. All results are digital.
