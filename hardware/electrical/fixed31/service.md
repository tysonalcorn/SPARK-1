# Fixed pack service and assembly dependencies

**Review the geometry with an inert model. Do not remove the existing gate, handle a live pack, machine the chassis, build this module, charge or energize anything.** The proposed arrangement eliminates routine pack transfer. It cannot address the [structural failures](../../../docs/evidence.md) or make the present robot safe to handle.

## What fits

Coordinates are global millimetres. X is forward, Y left, Z up. [Fit source](fit.py) reads the public [assembly](../../../cad/assembly.zip) and [register](../../../cad/parts.csv). It removes only the 44 entries for module 03-battery in memory. It uses the retained 1,989 bodies at their registered positions. No shell, B24 or drive geometry is overwritten.

| Feature | Position and allowance | Decision |
|---|---|---|
| Lower bed | X −115…131, Y ±58, bottom Z228. Bed 3 thick. Four raised stops 2 thick and 30 high | Support by rib-00 and rib-01. No shell retention credit |
| Pack | Center X8, Y0, bottom Z235. Nominal 232 × 71 × 151 installed. Maximum 236.22 × 73.66 × 154.94 | Take the larger published metric or imperial limit on every axis, including tolerance. Nominal center Z310.5. Orientation needs manufacturer confirmation |
| Pad allowance | Containment X −113…129, Y ±40. Ceiling Z393 | Maximum pack leaves 2.89 each end, 3.17 each side, 4 below, 3.06 above. Include fabrication variation, aging and case deformation before crediting a liner |
| Bed attachment | Four M5 screw and slot-nut gauges, X ±62 Y ±50 | Seat in the current slot profile. Independently verify real insertion, keying against slip, thread engagement, uplift and positive retention |
| Uprights | Four 14 × 12 × 162 sections at X ±38 Y ±50. Four underside M5 × 14 gauges enter the posts through the bed | Install before the pan reaches the ribs. Final material, positive anti-rotation and bolt retention unresolved |
| Two crown bridges | Z393…396 plate, ears to Z377. Four M5 × 12 gauges point along X into the posts at Z385 | Shoulder the force on the metal posts. Do not squeeze the case. Sharp internal CAD corners stand in for a qualified bent or machined transition |
| Access | Four Ø14 × 205 axial driver gauges at Y ±50 and Z385, from X ±53 outwards | The front leaf and two rear lower skins block all four paths. Excluding exactly these panels clears all four. Previous vertical gauges meet upper structure |

[Original part gauges](parts.csv) model nominal bores and heads without thread form, locks, wrench swing, manufacturing radii or corrosion allowance. The protective cap and divider are reservations. The STEP contains the parked, guarded state only. The other service states are parameterized in the analysis. The tool gauges fit the approach, without establishing removal of the panels, extraction of the bridges or the hand clearance for turning the driver.

### Cable and charge door

The user should see only the matched charging pocket, with a guard physically blocked whenever the vehicle can draw current. Do not expose the load connector as a second charging option.

| Service case | CAD evidence | Disposition |
|---|---|---|
| Unchanged T8_L1_leaf | Blocks both straight reaches | Keep unchanged on the reference article |
| 47 × 96 R4 opening centered at Y80.5 Z316 | Charge and service approaches clear | Reject routine exposure of both pockets |
| 42 × 36 R4 opening centered at Y81 Z285 | Charge gauge clears by 3.0 mm. SB50 approach still intersects the leaf | Reserve for a guarded shutter. No panel release |
| Workshop service | Remove the complete fore leaf from the access model. Move the mated load harness locally along +X by 20 mm | Straight travel is a clearance requirement only. Verify actual unmating stroke, latch and strain loop |
| Forward misplacement | Shift the body cable 15 mm forward then add 20 mm of travel | Both wires meet the leaf by about 129 mm³ each. Preserve the rearward connection datum |

For the smaller opening the protected PP45 gauge faces +X at X127. The rectangular approach is Y64…98 and Z271…300. The service break faces +X at X30 with its own guard. A separate horizontal dielectric partition occupies X21…137, Y64…100, Z304…307. The compact fore opening leaves about 8.9 mm toward the +Y edge of the panel bounds. Review the residual web, structural backing, impact resistance, liquid ingress, glove access, cable snag and guard before considering a changed panel.

**Lead placement is the largest fit uncertainty.** The modeled breakouts at X−81 and Y36.83 are assumptions, not manufacturer data. Charge conductor centers are at Z279 and 289 with 4 mm jackets. The discharge pair is at Z331 and 341 with 5.5 mm jackets. A straight 8.17 mm followed by a quarter circle of centerline radius 36 mm reaches Y81 at X−45. The final straight to X91 or X−24 gives about **200.72 mm charge and 85.72 mm discharge** per lead from the case to the housing. Moving a discharge run 20 mm forward leaves 10.42 mm at the aft left post. Moving it 40 mm forward intersects that post by 289.37 mm³. These challenge cases translate the housing end too. No acceptable lead can be inferred from a catalog case dimension alone.

A separate mated-state model removes the service cap. Its conservative second housing adds 54 mm with no mating overlap credit. A pair at Y76 and 84 bends upward from X84 Z336 through R36 to X120 Z372 and ends at Z418. This adds 102.55 mm per conductor beyond the housing to a **local handoff only**. Space beyond that point, tail freedom, bend limits, endpoint movement and the protected route to the disconnect are unresolved. The entire modeled 20 mm pull is screened with three overbounding prisms for the mate, arc and risers. The arc and riser bounds come within 2.25 mm of J24_returnL1. The remote end is assumed free. A fixed endpoint needs a validated flexible loop and pull test. No actual extraction stroke or cycle life has been established.

## Workshop sequence for review

1. Establish a rated independent fixture and passive restraint concept. In the virtual subassembly, keep the pack absent and examine the four lower post screw paths before the pan is fitted. The lower screw heads pass between the ribs.
2. Locate the pan on the lower ribs with the four slot stations identified in the register. Confirm independent shear restraint, nut seating and visibility before any upper assembly. No drilling, adhesive retention or skin load sharing is assumed.
3. Review a fully padded dummy using the largest gauge and the actual lead drawing. Capture it on the bed with broad fitted liners. The two positive bridges must still retain the mass after a credible fastener loss. They share one pan, so verify separate secondary capture. At 4.5 kg, static gravity is 44 N and a 3 g inertial comparison is 132 N before factors. Neither is a certified design load.
4. Review the protected lead exits and body-side strain supports, then close the bridge fasteners from the fore and aft ends. Confirm no damage at maximum pack size, movement or preload. Keep skins off until fastener access, anti-rotation, insulation and alignment have been inspected.
5. Fit-check the guarded charging pocket separately from the service break. Recheck the full surrounding structure after the upper decks and dedicated protective parts are modeled. Leave the fore panel unmodified pending approval.
6. For major service require rated support of the upper structure, an approved independent isolation and discharge procedure and verification of both sides of every break. Both battery leads can remain live. Remove the necessary panels and upper equipment under an approved support plan before any lifting path is considered. The tool result does **not** qualify pack replacement or user lifting.

## Electrical acceptance

[Connector and inhibition register](interfaces.csv) identifies functional paths, local gauge lengths and missing proof. No polarity is inferred from housing orientation. Charge and discharge leads may share an internal return. No electrical isolation is inferred between them. The vehicle handoff is incomplete until a confirmed, adequately protected battery entry reaches the independent isolators.

- **Charge** — require verified orientation, installed-use permission, matched US charger and independent temperature limits. External mains only. Require protected terminals, source-side charge-lead short protection, no chassis return and dry ventilation with every robot fan off. No simultaneous operation, charging through the discharge connector or unattended charging.
- **Physical exclusion** — isolate the workstation, all robot loads, precharge and standby paths first. The independent stop and passive restraint must remain effective on total power loss. Require a guarded DC-rated service isolator Q and an independently proved second disconnect. Their actual open state and zero load current must be proven before a charge shutter can open. Charger insertion must mechanically inhibit reconnection. A parked plug or a single sensor is insufficient. If proof fails, keep the shutter shut.
- **Service** — preserve the factory SB50 as a protected, two-pole visual service break after independent no-load isolation. No hot unplug, hot swap or use as an E-stop. Confirm actual key, polarity, mating retention, finger protection, conductor size and connector thermal ratings. The [Anderson mounting clamp](https://www.andersonpower.com/product/powerpole-15-45-mounting-clamp-2-or-4-pole/) is a retention reference only. A dust cover cannot prove electrical safety.
- **Heat** — rated DC output can reach 147 W for the NMC charger and 116.8 W for the LFP alternative. Most of this energy is stored. An illustrative 100 mΩ pack would dissipate 2.5 W at 5 A or 1.6 W at 4 A before BMS, balancing and interface heat. Qualify actual hottest cells and connections in the enclosure. No charging on damage, swelling, overtemperature or uncertain identity.
- **Fault proof** — independent review must cover shorted and open leads, stuck contacts, backfeed, connector heating, lost stop supply, shutter jam, broken feedback, blocked ventilation and voltage recovery without automatic restart. Only separately approved inert fixtures and qualified low-energy evaluations should precede any high-energy review. No physical tests are recorded here.
