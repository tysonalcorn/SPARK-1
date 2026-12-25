# S31 · Can continuous plates replace the split wheel carrier?

**Reject this layout. Keep S30 as the parked reference.** The proposed frame moves loads away from the narrow carrier feet, but concentrates them at the post slots. Four bolts touch the tire envelopes, ten intersections cut through the rear panels, and the change adds about 1.26 kg. Both designs remain on hold for fabrication, lifting, power and motion.

[84 study solids](results/Direct.zip) · [Load cases](loads.md) · [Stock and cost](sources.md) · [Access and decisions](review.md) · [S30 assembly](../../docs/assembly.md)

![Sections of the motor plate and the rear bolt crossing the retained lower panel](results/direct.png)

## What changed

| Question | S30 reference | S31 alternate |
|---|---|---|
| Upper support | Four posts, pilots, barrel nuts and crossmember. Small temperature or prying changes can eliminate the preload window. | Two continuous plates pick up eight shoulder keys on four posts. Steel spacers seat in opposed pockets. |
| After one support loss | Shifted contact at the post face gives 8.372 kN tension demand. | Up to 6.109 kN at the first key level. The left slot wall shows 813 MPa in a simplified strip model against a 172 MPa material screen. The two cuts are at different heights. |
| Wheel load path | A 5.519 kN challenge needs 17.517 kN per M6 at ideal sharing, above the conditional 16.7 kN proof. | The M6 feet disappear. Losing one station raises the sleeve comparison to 619 MPa against a conditional 414 MPa. A separate combined fault overloads the M8 face comparison. |
| Fit | 2,033 registered bodies. Carrier retention and tool access remain open. | 2,058 bodies in the comparison. Straight access blocked on 34 of 40 paths. |
| Total mass with base targets | 64.338 kg nominal, 74.625 kg broader estimate | 65.595 kg nominal, 76.716 kg broader estimate |
| Historical stock | $660.26 subset | $916.90 subset. The scopes differ and exclude machining. |

**Next decision.** Define how a stationary fixture would restrain the frame independently of the wheels. The imposed 3 g forward and 3 g downward comparison puts the resultant beyond the front caster even under favorable mass placement. Normal floor braking and push loads require separate checks. Preserve the approved exterior and hold further frame variants until the [interface questions](review.md) are answered.

## Inspect or reproduce

Use millimetres with +X forward, +Y left, +Z up. Hide the 59 prior bodies in [changes.csv](results/changes.csv) and add the 84 with IDs beginning `D31_`. Open either Direct.step or Direct.brep at the original origin. Both follow [add.csv](results/add.csv) order. The overlay contains deliberate evidence of clashes. The [parked CAD](../../cad/assembly.zip) and [mesh register](../../print/index.csv) remain unchanged.

Run from the project root using Python with CadQuery 2.7.0, NumPy 2.3.5, SciPy and Matplotlib 3.10.8.

```sh
python3 -B tools/check.py
python3 -B tools/loads.py
python3 -B studies/s31/replay.py --cad
python3 -B studies/s31/replay.py --rebuild ../s31-review-output
```

The final command requires a new folder outside the checkout. It rebuilds the solids, sections, interference checks, mass and load tables, tool gauges and mesh crosswalk. It compares all CSV fields with small numerical tolerances. The two CAD reimports check solid validity, bounds and volume. STEP and ZIP timestamps and image metadata may vary. File hashes identify the archived set.

The [project license](../../LICENSE) covers original design, text, calculations and illustrations. This study uses public project geometry and dimensional gauges. Supplier links are citations only. No supplier models, manuals, printer profiles or controller functions are bundled.
