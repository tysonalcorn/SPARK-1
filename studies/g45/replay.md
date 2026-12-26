# Replaying G45

Original project geometry and calculations for engineering review under the project MIT license. Supplier links describe comparison data only. No supplier CAD, photos or drawings are redistributed. Treat the drawing discrepancies, access limits and failed cases as part of the result. All physical and procurement gates remain closed.

## Inspect without the peer archives

Open the [neutral drive assembly](results/pod.step), [tray sample](results/tray_pair.step) or [cable retention sample](results/holder_pair.step) separately. Each is a comparison at a particular pose. The [full parked vehicle](results/overview.brep) uses [matching solid order](results/overview.csv). It intentionally omits the failed external brake solids, propulsion battery, selected controllers and alternate grips. Preserve empty space for tools and hardware. To load the vehicle with CadQuery 2.7 use the following from this directory.

```python
import csv
import cadquery as cq
s = cq.Shape.importBrep("results/overview.brep")
with open("results/overview.csv") as f:
    parts = dict(zip((r["id"] for r in csv.DictReader(f)), s.Solids(), strict=True))
assert len(parts) == 1985
```

Use `python3 -B audit.py` for an inventory, dimensional and negative-control audit of the archived data without peer inputs. The manifest accompanying the ZIP supplies byte checks. Never trust occurrence counts as order quantities. No control or application software is included.

## Regeneration

Use Linux, Python 3, CadQuery 2.7.0, NumPy, Pillow, DejaVu Sans and g++ for the optional engineering projections. Place the six exact ZIPs in a separate directory `inputs`. [common.py](common.py) rejects input digest changes. G43 supplies the link map, G44 the revised joint solids and pose/load tables, S44 the exact L22 joint package, EE45 the 16-piece service substitution and numerical comparisons and L22 the visual finishes, palette and original C++ rasterizer. The local [loop](input/loop.brep) and [panel](input/panel.zip) are original S45 components frozen independently of its different caster arrangement. The loop removes only the earlier perch. [Adders](input/adders.csv) contains signed S45 cover and panel mass changes with matching source digests. Do not retire the eight remaining B24 items or add the 68 original running-gear items. These frozen ZIP names and SHA-256s are the input contract.

* `SPARK-1-EE45-review.zip` — `535e6a62d65419dc3532c05a359675b60748874f2689ae38bfd697bd54362073`
* `SPARK-1-G44-frozen.zip` — `c7546ed3c9a13aa1bebe99d61cd78bd3870eed482d89f5388d8a824566c8308a`
* `SPARK-1-S44-review.zip` — `5b68234932cc2e390193e97f962005e94a8d71c871726e8f0b0200230c398dc6`
* `SPARK-1-G43-frozen.zip` — `ac8ea8e0e717e01f552190f4a90d2317de55952029eaefe1f9ec0bf8b71cbfcd`
* `SPARK-1-L22-review.zip` — `9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb`

* `SPARK-1-L23-review.zip` — `8f179f7dfc2cd6c3b3b28d25509107801c27d863435cb094469953fda76aac39` for the supplemental service study only. [guard.py](guard.py) pins that digest before use.

In a clean working copy run the following sequence. The third argument is the output directory. Regenerating data may change STEP timestamps and floating-point tails. Check volumes and tests, then preserve the original archive for audit. Review the pinned C++ source before compiling the optional views.

```sh
set -e
for job in common pod fit hand qa limits decision guard cluster collar plate
do
    python3 -B "$job.py" inputs review
done
python3 -B audit.py review
```

[Hand gauges](hand.py) intentionally use different closed gaps for the two tooling alternatives. [qa.py](qa.py) reimports all 1,985 BREP bounds, four STEP sets and selected task sweeps. Values above 0.0001 mm³ are flagged in the hand check and above 0.00001 mm³ in drive checks. Shape intersections can return zero at a tangency or fail near a tolerance. A clean sampled table does not prove clearance at all intermediate poses. Use the per-station geometry and nonzero sensitivity challenges during independent review.

[Balance](limits.py) uses the EE45 *allocation*, including unchanged estimates. [Decision](decision.py) rebuilds the reach ledger with growth using a 5 mm task grid, with neither joint-limit nor collision filtering on those 375 force-only rows. In that ledger a 15 g tool allowance is charged to all tasks including level reach. [Actuation](results/actuation.csv) instead retains G44's level tool so baseline overloads stay reproducible. The weighted support reactions are a four-corner hypothesis. The speed and arrest screens are sensitivities only. Data, engineering sketches and fixture assumptions do not supersede the parked release baseline.
