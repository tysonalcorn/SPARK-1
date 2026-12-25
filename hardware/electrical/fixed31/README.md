# EE31 · A fixed low battery and staged startup

**Reserve the 720 Wh Aegis pack envelope. Keep the battery off the robot.** This proposal replaces the sliding bay with a fixed metal cradle, moves the bridge screws to accessible faces and separates a small charging door from a protected workshop disconnect. It leaves the [public parked model](../../../cad/assembly.zip) unchanged.

> [!IMPORTANT]
> Digital engineering study only. No fabrication, assembly, pack handling, charging, startup or mobility approval. Keep the current battery gate restrained. Keep the charger, host and motion branches physically disconnected. The frame, braking and arm arrest issues in the [system review](../../../docs/evidence.md) remain open.

![Service views and separation of power functions](layout.svg)

## Decision for systems review

| Interface | Digital result | Remaining decision |
|---|---|---|
| Cradle | 29 original gauge solids replace 44 parked battery records in a temporary comparison. No positive overlap in the parked checks | Verify padded case limits, shear keys, secondary retention, shock and single-fastener loss |
| Tool access | All four vertical approaches fail. All four end-facing approaches clear after three lower skins are excluded | Prove panel removal, fastener retention, hand space and supported teardown |
| Charge door | A 42 × 36 mm R4 opening in a temporary panel copy clears a straight charge-plug gauge by 3 mm and still blocks the service plug | Qualify a guarded shutter, connector, impact protection, wiring and physical isolation |
| Discharge cable | Moving the mate 15 mm aft restores clearance through a modeled 20 mm stroke | Actual lead origins, bend data, retention, unmating stroke and a moving service loop are unknown |
| Source | At 25.6 V open and 205 mΩ, the unrestricted overlap draws 16.17 A. A stationary controller-only proposal reduces it to 9.40 A with torque inhibited | Demand separation must be enforced in hardware. At 24 V with the same resistance the staged case fails |
| Endurance | Pi mixed proxy 3.07 h at 75% usable, 2.45–3.47 h sensitivity. Continuous rolling 2.58 h at 75% | Only 3.86 W average margin for three hours. Actual survey and arm duty are unmeasured |

[Service and retention](service.md) · [Source and startup](power.md) · [Supplier evidence and partial cost](sources.md) · [Parked gauges in STEP](Fixed31.step) · [Native clearance records](clearance.csv)

### What the change costs and weighs

Factory battery and charger price is $449.98, excluding tax, freight and the rest of the system. The product listings and charger manual conflict on the output connector. The $604.98 Bioenno pair is the better documented fallback, adds 2.7 kg and requires different retention. Neither pairing has documented approval to charge inside this installation.

The [mass account](mass.csv) uses [volumes](parts.csv) at 2.70 g/cm³ for aluminum and 7.85 for steel. Modeled metal is 0.717 kg. Add 4.5 kg pack and 0.400 kg allowances for padding, shrouds and lead support to get **5.617 kg**. The [public nominal vehicle estimate](../../../validation/budget.csv) is 64.338 kg. With a 0.890 kg planning credit for replaced cradle and cable hardware, nominal becomes **64.565 kg**. With no old hardware credit beyond the same pack, carry **65.455 kg**. Use the latter until exact mass shares are reconciled. These are incomplete estimates. They exclude unresolved isolation, backing, restraint and any additional protective hardware. Do not add the external charger to vehicle mass or count the installed pack twice.

### Reproduce without hardware

From the repository root, with Python 3.11 or later, use two fresh scratch directories outside the worktree. Only the CAD replay requires CadQuery 2.7. No network, controller or manufacturing tool is used by these scripts.

```sh
python3 -B hardware/electrical/fixed31/power.py ../review-power
python3 -B hardware/electrical/fixed31/fit.py ../review-cad --step
```

[Power source](power.py) writes [72 static cases](source.csv), [30 capacitor bounds](capacitors.csv) and [eight duty sensitivities](energy.csv). [Geometry source](fit.py) verifies the public CAD input digests and evaluates the retained solids and the candidate in global coordinates. The 150 near-pair records include deliberate failures. Bounds farther than 2.001 mm are screened out except selected diagnostics. Negative box gap alone does not establish interference. Check the positive common volume and closest distance columns. Touching fastener seats and mating faces have zero gap by design. The optional STEP export round-trips the gauge count, validity and total volume. Compare geometry and tabular results, since STEP file metadata can vary.

This package contains original engineering material under the [MIT license](../../../LICENSE). Manufacturer links serve as references. No external part model or control application is included.
