# SPARK-1 • G47 mechanical review

**Keep the 90 mm shoulder and twin saddles for inert comparison only.** The same-width 9 Ah series arrangement is useful as a fit sample but cannot supply the longer duty. Two independent 30 Ah packs leave room for ordinary mixed use on the modeled energy budget. They make the machine 84.7 mm wider than the 629.7 mm narrow body. This change to the silhouette needs review. No configuration has demonstrated safe motion.

![Orthographic views of the actual parked body, open drive saddle and horizontal fixture](results/G47.png)

The parked view includes the 315 + 305 mm arm, revised shoulder, curved jaws, tray, segmented pod skins, front power shield, guard structure, bearing hardware and the backup rollers. The right views intentionally isolate the structure before closure and one workshop receiver. The display uses trim colors on CAD faces. The transparent eye window and one nonphysical exclusion volume are omitted from the raster. The four guide-end bore pairs and four raised connector gauges were corrected after this plate. Those internal changes are in the [review assembly](results/vehicle.brep) with the [ordered solid map](results/vehicle.csv), 2,138 model bodies including gauges. The mast tip is 1,219.2 mm, upper crown hardware 1,141.35 mm. Wheel centers remain 472 mm apart, 378 mm front to rear.

| Question | Digital result | Decision |
|---|---|---|
| What does it weigh? | 106.657 kg parked, X +9.49, Y −15.09, Z 351.26 mm. High button Z 365.17 mm. | Only 3.343 kg to the 110 kg screen. No credit for unverified savings. |
| Will it pass an open doorway? | Outer width 714.4 mm. A centered 812.8 mm opening leaves 49.2 mm per side at zero yaw. At 5° the conservative width leaves 4.30 mm after 25 mm allowance per side. At 10° the allowance fails by 13.13 mm. | [Cross-section only](results/width.csv). No door swing, passage or field clearance claim. |
| Can the batteries be removed? | 128 sampled stages clear after reordering the side keepers. Four threaded guide pairs moved. Raised ports clear a nominal service tool. | [Cold workshop service](assembly.md) only as a design study. 100 of 144 geometric stack cases fail. |
| Can the base handle a common sill? | 6.35 mm step requires 19.17 N·m under elastic sharing or 29.68 under the rigid upper bound, against a 23.6 catalog reference. | Reject mobility. [Load paths and braking](loads.md) still require measured wheel sharing and independent protection. |
| Is the system ready to build? | Structural, energy, fall and fault cases remain open. | **No.** This is a digital design and inspection package. No purchase, shop work, test, charge or operating release. |

## Energy and alternative packaging

[EE47 A inputs](input/legs.csv) use separate D traction and U payload storage. The [BOOANT listing](https://booant.com/products/48v-30ah-ebike-battery-pvc) and [sheet](https://booant.com/cdn/shop/files/BOOANT_48V_30Ah_PVC_eBike_Battery_Datasheet.pdf?v=4232240813619971812) identify a 13S6P Samsung 50G 48 V 30 Ah, 6 kg comparison with 50 A JBD, SB50 option and XT60. Use the 40 A controller and 2,000 W application ceilings, never the BMS surge limit. Confirm exact option, harness exits, charging, impact protection, transport listing and permissible support pressure. The 300 × 140 × 80 gauge includes 5 mm total growth over 295 × 135 × 75. Neither PVC wrap nor the outside covers qualify as a safety enclosure. The additional [24 V DC converter](https://www.meanwell.com/Upload/PDF/RSD-300/RSD-300-SPEC.PDF) and contactors remain subject to electrical review. The two islands have no load sharing or live changeover.

The following inherited profiles use 42 V open circuit per island, 10 W extra load and 14 W per moving brake coil, with 75% usable and 20% of that reserved, giving 18 Ah per pack. These are energy comparisons only. G47 adds mass, altered traction losses and unqualified service time. EE must rerun the complete mission before selection.

| Profile | Warm U / D in Ah | Stress U / D in Ah |
|---|---:|---:|
| Three hours | 9.77 / 8.50 | 14.24 / 12.03 |
| Four hours | 12.97 / 11.35 | 18.93 / 16.07 |
| 24 rooms, three floors, 469.38 min | 31.36 / 22.20 | 44.73 / 31.65 |

The [attended three-leg study with deferred desk export](input/desk.csv) has a worst stress stage of 16.53 / 12.99 Ah, 624.38 minutes if all the supplies are precharged. A 65% usable assumption puts U 0.93 Ah short. This would require repeated stationary exchanges and controlled offboard export. The 30-minute exchange assumption has no demonstrated physical basis. It cannot meet an unattended whole-building requirement. Keep 3 h mixed as the first sizing target.

Four [PSL-SC-1290](https://www.power-sonic.com/wp-content/uploads/datasheets/psl-sc-1290.pdf) series units offer 51.2 V nominal but only 9 Ah and 15 A continuous. EE47’s lower-profile study retains the old width and loses operating reserve. Retain that route as a harness study only. EE48’s 334 × 154 × 79 larger traction gauge produces 19 positive intersections in this unchanged cassette. The 370 × 89 × 137 alternative produces 18 upright and 8 turned. See [four mutually exclusive gauges](results/alternates.step) and [contacts](results/alternate_contacts.csv). Those results do not evaluate EE48’s separate replacement cage. To study that cage remove the 32 D-side traveling items in [cart_mass](results/cart_mass.csv) once, use its new lug datum and check service, roll, retention and power with actual mating leads. Do not mix the two traction packs or count both.

## Scope and provenance

See [assembly and service](assembly.md), [load model](loads.md), [replay map](replay.md) and [40 comparison lines](delta.csv). The two BOOANT references and incremental converter are $1,503.95 together. The larger Leadshine actuator reference is $859 before removing the earlier joint. These are overlapping prior price references, not a new incremental total. Shop labor, thermal parts, brakes, rails, interlocks, guards, cables, shipping and unresolved quotes remain open. No canonical procurement changes.

Original SPARK-1 engineering under MIT. Supplier names identify interface references. No supplier drawings or licensed CAD are included. All results are analytical or CAD-only.
