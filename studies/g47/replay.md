# Independent replay

The authoritative final pair is [vehicle.brep](results/vehicle.brep) plus [vehicle.csv](results/vehicle.csv). Read the compound's Solids() in CSV order. Units mm and axes X forward, Y lateral, Z up. Use the same OE CadQuery 2.7.0 and cadquery-ocp 7.8.1.1.post1 stack if possible. Python uses NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, DejaVu Sans and a C++17 compiler for orthographic rasterization.

## Configuration control

* The older 2,127-body [integrated](results/integrated.brep) study is the initial EE48 substitution interface, before front shield, bore revision and boot lift. It is incompatible with treating EE48’s new battery as an additive part. Only the 32 D cart names retire for that proposed substitution. Rebase mass moments, terminal clearances and receiver Y on any resulting geometry. No hardware has been selected.
* The [114-piece box](results/box.step) is an intermediate. Overlay [pod](results/pod.step), [draw lugs](results/draw_lugs.step), [front guard](results/guard.step), then [replacement guides](results/guide.step) and [ports](results/ports.step) by name with the eight renamings in replace.csv. Use the full vehicle assembly for dimensions. The [receiver](results/receiver.step) is separate and the [alternate pack gauges](results/alternates.step) intentionally overlap one another.
* The [STEP audit](results/roundtrip.csv) reimports eight new STEP sets, compares solid count and absolute volume deltas and tests each solid's validity. None establishes assembly strength. [QA](results/qa.csv) checks final order and bounds and named changed groups. Positive-volume testing uses overlapping axis-aligned bounds followed by OCCT common volume greater than 0.00001 mm³ unless stated. Exact tangency, grazing and threads require manual inspection. [Earlier adverse observations](results/audit.csv) are retained for comparison, not cumulative failures of the final revision.

## Inputs and rebuild

EE47 project authorization covers the original gauge geometry and data inputs. The seven embedded files under input/ match the filenames and bytes of hardware/electrical/ee47/{cad,tables,inputs} in SPARK-1-EE47-review.zip, SHA-256 cb3734baf25949587e046c03c0b27e0b5b336dd5626fc36b0fca8c5243dd5e6a. All other shapes are authored here or inherited original project geometry. Rebuilding from scratch uses two exact additional project archives in a local originals directory.

| Input | SHA-256 |
|---|---|
| SPARK-1-G46-frozen.zip | 58b40cb753494d4b8cce69b0f10ccc24ce212d967f26e827e07586203b6ed4b3 |
| SPARK-1-L22-review.zip | 9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb |

G46 contributes the 90 conversion and guard option and analytical baselines. L22 contributes only the original color lookup and CPU rasterizer. Supply trusted archives only. From studies/g47, run the following in an isolated scratch tree. The optional rejection trial runs before its replacement.

```bash
set -e
for study in foundation saddle skin reject transfer service staged nose view guide ports loadcase duty audit final
do
  python -B "$study.py" originals replay
done
```

Read replay/vehicle.csv against the provided results and compare numerical tolerances. Intermediate BREP compounds, a superseded access trial and large duplicate snapshots are omitted where source reproduces them. STEP timestamps and mesh tessellation may vary. No software interfaces actuators. Source URLs link to primary references without redistributing supplier assets.
