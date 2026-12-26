# SPARK-1 • L19 supported head study

**Hold both physical builds. Keep L12 parked.** The current recommendation is to review a bare, light crown on the G41 cradle in CAD before planning any complete head assembly. The cradle study avoids fitting a 450 mm bracket through an occupied space and avoids transferring an assembled head. Neither variant provides qualified fall arrest. This is a stationary workshop study. It changes no vehicle, public baseline, order or operating authority.

![Crown over the actual S41 tower and G41 fixture](SPARK-1-L19-G41.png)

## What changed

Use one column at a time. W and C are mutually exclusive evaluations of the same head. Both retain 590 upper members including the replacement crown and 64 collar pieces. Four interior collar sections are relieved. The crown and mast outline, independent azimuth and elevation eye assembly, 56 iris emitters, amber diffuser, coaxial camera, shutter disc, three power light elements and 24 halo emitters remain. Skin-on CAD omits the clear eye shield optically. The receiving tower begins above floor zero. The image is a fixture, not the full vehicle.

| Quantity | W · separate wall bracket | C · existing cradle |
|---|---:|---:|
| Receiving solids | 331 from S40 | 443 from S41 + G41 |
| Added solids beyond upper and collar | 48 | 40 |
| Integrated solids | 1,033 | 1,137 |
| Estimated addition on torso | 3.554 kg | 3.520 kg |
| Added to external support | 4.482 kg | 2.612 kg |
| Largest bare crown | 459 g | 459 g |
| One saddle plus jack | 1.361 kg | 1.306 kg |
| Priced stock and fasteners including pack minima | USD 794.13 | USD 127.45 |
| Additional jacks, pair | EUR 137.00 displayed | EUR 137.00 displayed |
| Additional bases, pair | EUR 66.80 before VAT | EUR 66.80 before VAT |

These figures omit the pre-existing receivers, anchors, tooling, retention system, protective enclosure, overhead for proof and machining. The separate bases are a business-only price comparison. No supplier quote, owner availability or checkout is implied. The shared USD 127.45 reference uses the same stock lengths in W, plus USD 0.68 of extra keeper screws and the USD 666 minimum pack in W. Two brackets consume USD 83.25 of that 16-piece pack. The spare 14 have no assumed resale value. Each 3 inch wide lower-shoe bar supplies two cuts, 76.2 mm for W or 95.25 mm for C. Each 2 inch wide bar supplies two 176 mm and four 16 mm cuts. Verify saw loss and flatness. See [incremental lines and links](delta.csv). Do not combine the scenarios, add to the earlier head estimate or overwrite the vehicle register.

The former 5.49 kg assembly is only a reported comparison. The 3.52 kg torso load is lower because the support stays outside the robot. Total additional material with supports is greater. The 459 g crown is a single handling stage, never a limit on handling risks. Upper assemblies, temporary support of the loose saddle and actual assembled lifting mass still require separate review. The USD figures exclude the cost of the original assembly and any cradle or building work.

## Findings for the systems lead

* W clears the 331-member S40 receiving fixture and the revised upper and collar, with no positive-volume hits in 217 logged checks. Testing all 702 head and support members against the 348 S41 tower bodies gives zero hits. W against the separate G41 cradle gives **54 hits across 16 members**. Combining those two assemblies is rejected.
* C uses the two G41 top bars directly. The exact 348 tower IDs and 96 cradle IDs share one table identifier, T_interface. The G41 table replaces the earlier one, leaving **443 unique IDs** by CSV union. An earlier peer note said 442. This package uses the actual ordered solids and preserves both input inventories. There are no seated interferences among the 40 added pieces and their receiving geometry, or between the retained 654 and the new receiver. The check does not resolve existing peer-to-peer conflicts.
* C keeps 16 blocked late drivers and two obstructed unrelieved box sweeps in [the raw trial](G41-fit.csv). [Ordered checks](G41-sequence.csv) clear the 16 drivers before the crown, 16 bolt entry gauges and 12 relieved-seat sweeps including ±1 mm position offsets. Four intentional ±4.5 mm shifts all hit the ribs. W retains four blocked post-skin drivers and two interference controls. Read [sequence and limitations](SERVICE.md) before using a count.
* A separate wall reaction is feasible in a vertical static screen. It remains unqualified as an independent safety system. The G41 supports share the foundation and can contact the torso. The S41 horizontal ladder, its 2 kg dummy and panel checks cannot be transferred to this installation. The S41 peers still report post interference at 0.05 mm plus 0.5° roll and slot sensitivity. Upstream supports remain on hold.
* The [concentric drive comparison](YAW.md) removes the pinion radial load from the actuator. Its independent bearing fails the most severe precision screen. No actuator is selected.

![Mutually exclusive wall version](SPARK-1-L19.png)

## Decision

Keep the upper geometry for context. Review the radius of the crown pads, stress at the collar pockets and positive lateral and vertical retention separately. The next useful evidence is an approved independent restraint and foundation design with a material and tolerance record. Do not load, assemble, print, actuate, capture data, order or use this study as a repair instruction. No fabricated part, physical test, supplier confirmation or handling approval exists. See [replay and provenance](REPLAY.md).
