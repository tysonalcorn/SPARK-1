# Stock, fastening and cost evidence

[Decision](README.md) · [Catalog links](catalog.csv) · [Quantity and mass by item](results/stock.csv) · [Individual changes](results/changes.csv)

## What the prices cover

These are historical US listing observations for comparison. They are neither current quotations nor orders. The twelve [catalog entries](catalog.csv) match each of the 84 proposed occurrences exactly once. Three entries lack prices. The quantities below refer only to the alternate frame.

| Group | Modeled pieces | Modeled kg | Historical stock USD |
|---|---:|---:|---:|
| 6061-T651 inner plates, 6.35 mm | 2 | 3.126 | 544.05 |
| 6061-T651 motor plates, 7.9375 mm | 2 | 0.820 | 178.07 |
| DOM tube spacers, 19.05 OD × 12.954 ID | 8 | 0.603 | 22.00 |
| 6061-T6511 end blocks | 4 | 0.701 | 55.01 |
| 20-2020 and 20-2040 posts, two each at 657 mm | 4 | 1.584 | 58.12 |
| M12 screws, high nuts and two washers per station | 32 | 1.102 | 27.67 plus nuts and washers |
| M8 end ties, nuts and two washers per station | 32 | 0.402 | 31.98 plus washers |
| **Total** | **84** | **8.338** | **916.90 priced** |

Only four replacement uprights are charged. No duplicate charge for retained crossrails, motor bolts or accessories. Stock totals include full priced packs. The S30 $660.26 subset covers different items. No defensible net purchase saving follows from subtracting one subtotal from the other. Freight, tax, material reports, independent restraint, gauges, outsourced machining, service tooling and inspection remain open.

The nominal [mass change](results/budget.csv) retires 7.081 kg and adds 8.338 kg. Replaced C30 pieces use the [existing ledger](../../validation/swap.csv). The other retired masses use public model volumes with 2.70 g/cm³ aluminum, 2.81 for the former rails and 7.85 for steel. Simplified threads affect masses. The guide allowance stays in full even though four caster envelopes are hidden. The broader case adds 10% to all positive entries and takes nominal credits only. The maximum no-room-for-reserve case is 77.779 kg. A qualified arm fall arrest, external restraint and final wiring mass remain open.

## Source boundaries

- [80/20 20-2020](https://8020.net/20-2020.html) and [20-2040](https://8020.net/20-2040.html) list 0.0247 and 0.0428 lb/in. The section comparison uses 6,826 and 12,133 mm⁴ on the weak axes and 172.37 MPa yield. [profile31.py](profile31.py) is a dimensional approximation. Require actual flanks, post bore, local thickness, straightness and manufacturer limits after drilling. No slot nut or clamp friction is credited as a structural shear path.
- [Kaiser Table 7.2](https://online.kaiseraluminum.com/depot/PublicProductInformation/Document/1010/Kaiser_Aluminum_Sheet___Plate.pdf#page=20) gives a 35 ksi yield reference for these T651 thicknesses. [Hydro 6061](https://www.hydro.com/globalassets/01-products--services/extruded-profiles/americas/ena-resources/alloy-data-sheets/hydro_2019_data_sheet_6061.pdf#page=2) gives a 35 ksi comparison for T6511. The paired 140 mm motor blanks leave only 24.8 mm across 12 in stock before kerf and edge cleanup.
- The listed 1020/1026 drawn-over-mandrel tubing has conflicting possible strengths. [ArcelorMittal DOM table](https://cdn.arcelormittal.com/media/czkadyfx/arcelormittal-dom-mechanical-steel-tubing-specifications-size-ranges.pdf#page=2) provides a conditional 60 ksi comparison, about 414 MPa. Require a mill report for the actual size, grade and treatment. No yield or hardness is guaranteed by a catalog title.
- [Socket head dimensions](https://eshop.boellhoff.de/out/media/pdf/ISO_4762_Stahl_8.8_zdpb1___en.pdf#page=1) and a [12.9 head envelope](https://fastener-express.com/fastener-technical/Metsocketcap-12.9.pdf) inform the simplified M12 × 1.75 × 100 geometry. Nominal grip is 76 mm including both 2.5 mm washers. A 12 mm high nut leaves 12 mm nominal projection. AF10 drive, AF18 nut and socket depth need confirmation. Verify usable thread, runout, transition radius and washer bore independently.
- Each auxiliary M8 × 1.25 × 90 tie has two 1.6 mm washers and a nominal 6.5 mm nut. Grip is 74.2 mm, leaving 9.3 mm projection. The threaded ties and the existing motor screws have different roles. The modeled motor face remains at |Y|206. Replacing 8 mm by 7.9375 mm plate leaves a 0.0625 mm gap behind each inherited motor head. Reseating a nominal 20 mm screw would require 12.0625 mm projection. Confirm actual hole depth, thread and bottoming reserve before specifying hardware.
- [ISO 898-1](https://standards.iteh.ai/catalog/standards/cen/24cb4085-b59b-4927-877a-23b00bd73724/en-iso-898-1-2013), [ISO 898-2](https://www.theiteh.com/catalog/standards/iso/8b276d4f-4e8f-4c8a-bd97-1be3ae4ad7ee/iso-898-2-2022) and [ISO 898-3](https://preview.sist.si/sist-preview/63232/5508adcf7c374ce4a568748bfd778d49/ISO-898-3-2018.pdf#page=9) supply only conditional property-class comparisons. M12 class 12.9 axial proof at 81.8 kN would impose about 534 MPa on the 153.23 mm² tube. The M8 8.8 comparison uses 21.2 kN and 36.6 mm² tensile area. Require actual fastener certificates, nut proof, washer support and full joint testing. No assembly torque or clamping target follows from bolt proof.
