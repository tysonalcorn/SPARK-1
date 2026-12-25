# Reading the parked assembly

**Digital review only.** Several fastener and support cases fail. Use this order for CAD inspection. No physical assembly, machining, lifting or operation is qualified.

[Exterior](S30-review-on.png) · [Open chassis](S30-review-off.png) · [Frame section](frame-section.png) · [Engineering findings](evidence.md)

Open the [full native BREP](../cad/assembly.zip) or selected STEP modules. Preserve the common origin, millimetres, +X forward, +Y left and +Z up. Filter [parts.csv](../cad/parts.csv) by module and keep row order. The one-based position indexes the full compound. The six bounds_mm coordinates give minimum XYZ followed by maximum XYZ.

A body may represent occupied space, a travel gauge, a mounting interface or a part. Counts are unsuitable for procurement. Colors distinguish groups. They do not certify materials.

| STEP module | Bodies | Dependencies and unresolved interfaces |
|---|---:|---|
| [01 · Frame](../cad/step/01-frame.zip) | 397 | Identify the crossmember, slotted posts, six M8 stations, two shortened receivers, rails and neck support. Inspect bottom access before adding adjacent modules. |
| [02 · Carriers](../cad/step/02-carriers.zip) | 68 | Compare G30 carriers and G25 wheel gauges with K29 rails. M6 proof fails. Caster envelopes provide no support. Brakes are unqualified. |
| [03 · Battery](../cad/step/03-battery.zip) | 44 | Review the parked B24 bay. Support transfer, gate capture, lead sweep and electrical protection are unresolved. Keep the gate restrained. |
| [04 · Systems](../cad/step/04-systems.zip) | 187 | Check compute, sensor and service spaces. Connectors, bends, isolation, cooling and consent controls need hardware evidence. |
| [05 · Tray](../cad/step/05-tray.zip) | 135 | Inspect T29 yoke, supports and parked cable. Sleeve alignment and washer motion can interfere. No payload rating. |
| [06 · Arm](../cad/step/06-arm.zip) | 130 | Parked G28 geometry. Some drivers require detached staging. Independent fall arrest, grip and attachment remain open. |
| [07 · Head](../cad/step/07-head.zip) | 664 | Inspect L3 eye, shutter, head drive, mast and pitch supports. Keep pitch restrained. F3 neck hardware remains with the chassis. |
| [08 · Skins](../cad/step/08-shell.zip) | 408 | Review panels, pods, trim and covers last. Check seams and independent removal. The covers are nonstructural. |

These are navigation groups. Some covers stay with their functional module. Detached test articles and later proposals are outside the installed model.

## Lower frame

![Foot joint and separate support study](frame-section.png)

The [25-body detail](../cad/crossmember.zip) duplicates positions 2009–2033 for inspection. The right side of the drawing shows a **separate rejected support fixture**, absent from the installed model.

1. Isolate the 220 × 270 × 16 mm crossmember at Z192–208. Find the underside pilots and six upper seats. Ordinary extrusion cannot replace the four machined solid-ended uprights.
2. Inspect the side path for each cross barrel, including clocking, engagement and clearance at the stopped slot. Screw insertion alone cannot prove barrel capture.
3. Inspect the six downward-facing heads at Z182.4. Later parts block access. Review [tool access](../validation/access.csv) and preserve independent support for each member and loose barrel. There is no approved torque.
4. Check the four rail ties and pilot clearances. A lateral key must engage before the shank at worst tolerance. Current registration cannot guarantee that order.
5. Stop at the simulated joint. Resolve carrier, restraint and deck failures before any physical transfer. Do not lift by the head, tray, arm, skin or wheel covers.

## Future gates

| Stage | Required evidence |
|---|---|
| Digital fit | Reconcile seats, plugs, tolerances, driver withdrawals, guards and motion envelopes on one revision. |
| Inert samples | After separate approval, inspect unloaded seam, hole, optical and joint coupons. Record material, dimensions and deformation. |
| Captive test articles | Require rated fixtures, guarding and independent secondary restraint. Qualify support loss, retention and power loss on isolated modules with dummy loads. |
| Complete hardware | Require measured mass and balance, electrical protection, independent stop, battery capture, arm stow interlock and drive braking. |
| Task demonstration | Start with authorized mock fixtures. Independently qualify tray pickup, elevator buttons, door passage and cable alignment. No field, egress, stair or live host test follows from a CAD check. |
