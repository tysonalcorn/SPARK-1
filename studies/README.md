# SPARK-1 • Stationary torso study

**Research only. Keep the stand, panels and vehicle on hold.** No fabrication, assembly, loading, lifting, printing, connection to power, purchasing or operation is approved. This branch preserves the parked S30 vehicle and its [engineering BOM](../BOM.csv). The research fixture has its own stock comparison.

The Socially Perceptive All-Purpose Robot Kit needs a supported, serviceable frame. This study asks what can be checked before fitting any working parts. The independent review reproduced all 136 reaction cases and 21 archived slice summaries. A bare frame can still reach its tipping edge at about **12.27 N** in the simplified model. Losing one support under the 100 N challenge demands up to **596 N** at a post. The support, joints and service sequence need qualification before any inert trial.

| Evidence | Scope |
|---|---|
| [R44 independent review](r44/DECISIONS.md) | Contact areas, missing supports, anchor access, fastener conflicts, material and slicer comparisons |
| [S40 stationary torso review](s39-kit/README.md) | [Eight illustrated pages](s39-kit/S40-review.pdf) and [inventory](s39-kit/manifest.csv). Read the corrections below first. |
| [S39 CAD and sources](s39/README.md) | 331 fixture bodies. A separate 2,343-body parked comparison includes earlier unqualified studies. Keep both outside the installed BOM. |
| [Earlier R39 research](https://github.com/tysonalcorn/SPARK-1/tree/242759aabd9d43e75986785785afe4fbe366af1d) | Prior research context only. No earlier study tree is merged here. |

## Corrections to the frozen review

The S39 and S40 files retain their original bytes. Use these annotations when reading the S40 PDF.

| Page | Clarification |
|---|---|
| 1 and 3 | The completed frame view already contains the rear middle rib. In [stage 04](s39/assembly.md) it is absent to preserve the front lug approach. |
| 2 | The four M5 × 40 post screws approach from below. The modeled heads sit 1.70 mm inside the plate underside. The outer openings reserve separate anchors. |
| 4, left | The image shows an exploded **front lug**, as identified in [detail A](s39/results/details.png). The two M4 × 12 at X41 and Y54 or Y72 approach from above. The M5 × 25 runs along +X at Y63. The paragraph describes separate strap-to-upright fasteners at X18.6 and X28.4, which approach from below and are outside this crop. See [part bounds](s39/results/parts.csv). |
| 6 | The archived preset list gives two incorrect filament parent URLs. Read the corrected hash-matching URLs in [profile sources](r44/profile-sources.csv), indices 2 and 3. The alternate library parents at indices 15 and 16 changed the nozzle settings from 240/235 °C to 255/255 °C in four offline comparisons. Both remain unqualified. |
| 7 | The transfer schematic is mirrored relative to a top view and has nonuniform scale. With +Y drawn right, +X should point down for a top view. The arrow indicates the proposed +Y transfer only. |
| 8 | The [separate saddle comparison](s39-kit/results/separate-saddle.csv) shows M4 and M3 major-diameter envelopes overlapping by 1.260 mm³ at Y+18. The installed screw stops short. The pilot envelopes leave 0.10 mm of material. There is no observation of actual thread damage. |

## Reproduce the independent checks

Start with a disposable, byte-preserving checkout. Keep these studies separate from live printer or robot interfaces. The readback and archived checks require no machine, network or device connection once dependencies are installed.

```sh
cd studies/s39
python3 -B verify.py --readback
cd ../r44
python3 -B restore_input.py
python3 -B packet.py
python3 -B fixture.py
```

The local restoration script validates the 71 archived file identities and the reconstructed S40 container before saving its input. It was checked with Python 3.12.16 and zlib 1.4. Different deflate libraries can produce different bytes. A digest mismatch stops the check. See [the replay notes](r44/README.md) for dependencies and optional offline slicer analysis. [The recorded replay table](r44/slice-audit.csv) contains 21 jobs and four alternative settings comparisons. Upstream slicer files and machine jobs are excluded.

The [S39 stand replay](s39/replay.md) uses its included seed. Full historical vehicle regeneration additionally requires S38b, G39, L16 and EE38 inputs outside this package. Treat references to those inputs and other absent studies as historical comparisons. The archived R44 text mentions an administrative recovery note that is omitted here. Use [the branch inventory](../FILES.csv) and [checksums](../SHA256SUMS) for the files present.

The fixture comparison covers **$576.33** in stock, fittings and supplier cuts. Separate filament, unfinished machining, several fasteners, bench anchorage, capture, tax, freight and rework remain outside that figure. No fixture prices have been added to the vehicle register.
