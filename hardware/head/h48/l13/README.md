# SPARK-1 L13 • Catalog yaw stage and original pupil

**Do not adopt the stage as drawn.** The commercial actuator eliminates a separate drive, transmission and spindle stack. Its projected trigger hits the stage bolts, the parked load path can partly unload, and the combined bearing rating remains unknown. Keep the earlier restraint baseline frozen for comparison. The L13 files define a disconnected fit study for independent review. They do not authorize procurement, fabrication, service, powered motion, travel, lifting or recording.

[CAD sheet](SPARK-1-L13-CAD.png) · [Three illustrated pages](SPARK-1-L13-Review.pdf) · [Assembly and service](service.md) · [Loads and safeguards](review.md) · [Incremental register](delta.csv) · [Reproduce](replay.md)

![Original CAD comparison, complete exterior and selected components beneath](SPARK-1-L13-CAD.png)

## What changed

The commercial HRP85 and iCL57 replace the L12 lower stack. A single bridge attaches directly to the two 20 mm structural ribs at X ±62. A small pad and revised plate carry the retained tilting upper. Four through-fastened spacers restrain yaw at neutral. The split clamp seats the rotating electrical interface. Four separate printed panels conceal the mechanism. Metal carries the head. A separate safety enclosure, fall arrest, guarded service support and protected wiring are still missing.

The existing 56-pixel iris and microphone-free camera share the moving pupil behind a physical shutter. The original navy, ivory and orange shell, gaze drive, powered-state indicators, two-axis antenna, touch and RGB parts, physical pitch lock, stationary microphone geometry and speaker remain. No change to the underlying lens, electronics, tray, main arm, frame or reference sensor boards. The new collar follows the existing colors. The clear front pane is hidden in the CAD views to expose the lens. The cutaway also suppresses fasteners and trim associated with hidden panels.

| Same quantity basis | L12 | L13 |
|---|---:|---:|
| Head records including mounting interface | 823 | 745 |
| Assigned mass including parked supports | 5.282 kg | 6.312 kg |
| S36 fixed assembly records | 2,233 | 2,149 |
| Lower-stack replacement scope | 152 outgoing records | 74 incoming |
| Upper edits | Original pockets | 16 captive seats across 8 panels |
| Single-quantity internal comparison, with fixed audio | $8,247.29 | $6,155.44 |
| External rates with original lots held | $9,580.17 | $7,383.44 |
| External rates with adverse processing on new items | $9,580.17 | $8,358.46 |

**Integration.** [Core](results/core.zip) and [revised upper seats](results/seats.zip) are ordered, original BREP solids in mm. All 74 new parts had zero detected nominal volume clashes with the parked reference in [the local substitutions](results/installed.csv). The eight edited members were checked separately on the retained upper. No full-body all-pairs repeat, physical fit or mission clearance follows. Remove the six old body screws in [the delta](delta.csv) only in this virtual substitution. The 1.030 kg increase is within the head ledger, before any credit for those six screws. Do not stack S36, L12 and L13 occurrences. Model pins, coordinate system and replay are in [the review instructions](replay.md).

### Alternative compared

The [FLIR D300E GigE](https://oem.flir.com/products/ptu-d300e-gige/?model=D300E-SD-SC-000-SS) provides a useful integrated pan/tilt benchmark with continuous yaw and through-data. The [outline and ratings](https://movitherm.com/wp-content/uploads/2017/01/FLIR-D300E-GigE-Datasheet.pdf#page=2) give about 180 × 217 × 330 mm, 12.7 kg and 15.8 kg top payload. Its height exceeds the 115.7 mm between the Z865 rib face and Z980.7 crown underside, and its mass alone exceeds this entire head. A [related D300E family listing](https://movitherm.com/product/flir-ptu-d300e-ex-for-payloads-up-to-90-lbs/) shows $16,485–28,429. That listing does not price the exact configuration. Check through-power limits separately. It cannot replace the fixed interface without a chassis redesign. Retain only as a benchmark. The [prior PRT trial](../l12/README.md) has its own confirmed guard interference.

## Where the money went

USD reference snapshot, 2026-12-25. No direct quotes requested or obtained. Use **one** row of [the comparison](cost/compare.csv) for a like-for-like engineering sensitivity. [Catalog pair](cost/drive.csv) $209.56 and [58 hardware pieces](quotes/fasteners.csv) $11.96 are included once. No independently verified supplier package covers the complete unit. The [work estimate checklist](cost/quote-gates.csv) records the missing basis. Protected drives, a verified rotary assembly, actual inspection and assembly labor, swaging setup, revised skin slicing, safety work, thermal and optical qualification, remaining unresolved electronics, freight and taxes could materially change the result.

- [Removed scope](cost/pools.csv) includes $969.74 of reference stock and washers for the old K10/K05 scheme and $1,572.18 in internal plate, bar, forming, turning, pin and stay operations before displaced PETG. These are conditional estimating credits. Existing stock is a sunk cost. Retaining both rail schemes defeats the saving.
- [New work](cost/operation.csv) still requires nine metal parts across five job groups. They cost an estimated $599.35 at the grouped rates, plus $79.37 for four nonstructural panels. M26 and the four soft catches remain. The old B126 plate is reversed once. The [$229 conditional downsizing](cost/lots.csv) requires the shared nesting in [91 reservations](cost/nest.csv). New stock adds $51.10. Keeping original sizes adds $229 to the grouped case. NOX has a $180 order minimum. Use the listed 8 × 8 and 12 × 36 size choices and verify the selections at each link. During review, 8 × 8 varied from $48.07 to $48.34 and the half-inch 12 × 36 from $283.68 to $283.28. Preserve the original comparison prices and reprice a single basket before any decision.
- [Carried work](cost/split.csv) still includes $1,460.91 in shared allowances, including optical, polymer and soft items, $398.63 of shared family setup and substantial retained plate and small-part machining. The crown and elevation frame alone carry about $492.47 in processing. Consolidating the drive does not eliminate custom optics, retained pitch, the antenna, audio or controls. A further reduction would need a qualified commercial upper module or a complete design-for-assembly review of the upper, beyond this decision.
- Grouped saving is **$2,091.86, 25.36%** before unresolved work. Only $30.03 remains to preserve 25%. Holding external rates and lots gives 22.93%, falling to 12.75% with adverse processing. Even the favorable result remains a specialist build. No all-in or home-budget price is established.

### Keep procurement separate

The [existing order join](cost/shared.csv) reproduces 36 head plus 7 audio groups worth $383.8629 in the prior comparison. L13 would displace one of two S30-B036 servos and S30-B040/041/042, collectively $76.60 of those references. **$307.2629 remains common at order-group level**, including E-Y0 pending cable review and the shared Pico lot. This is a duplicate-order warning. Applying $307.26 as a blanket credit or adding a head comparison to vehicle cost would both be wrong. Review B192 and B193 against ME-22 and ME-19 for possible $0.52 pack coverage. B185 is retired. Check the eight new 14122 positions against ME-ST03 by physical station. Current demand already allocates 38 to other named uses. No spare credit. Confirm individual thread lengths, grade, pack minimums and pricing tiers. Keep LOT-NECK, HEAD, EYE, AUDIO, BOARD and looms reconciled by occurrence. All prices and CAD changes here are incremental scenario records. No shared order file, BOM, index or release is changed.
