# G32 · Can the arm and tray be assembled?

**Stationary CAD review only.** This study finds a missing shoulder connection, proposes a metal connection and checks a way to stage the tray as a removable module. The installed [S30 model](../../docs/assembly.md) remains unchanged. There is no fabrication, lifting, service, testing or motion release.

![Separated CAD views showing the shoulder tie, wrist screws, four tray sleeves and the wheel pilot](results/assembly.png)

*Each view uses selected CAD solids at its own scale. Orange highlights a different part in each view. The offsets expose joints and do not represent validated extraction paths.*

## What changed

| Area | Digital result | Decision |
|---|---|---|
| Shoulder | Both original webs touch the tie without a fastener across the joint. Four new M5 stations clear the model and straight tools. | Review the connection under load. Keep the arm independently supported. |
| Arm service | Moving the actual screw solids confirms 13 trapped case screws and four root screws blocked by head panels. | Review the joints as separate subassemblies. A clear driver path alone is insufficient. |
| Tray | At 0.021° roll the original outer sleeves hit the yoke. A smaller sleeve clears that case and loses 10.51% of its bending stiffness at unchanged material. | Retain the change as a fit comparison. Verify strength and restraint before adoption. |
| Wheels | An inward shift of 0.14 mm clears all modeled carrier fasteners while intersecting the pilot. The eight M8 screws have zero nominal bottoming reserve. | Reject the parked attachment for load or motion. Keep alternative frames separate. |

[Study CAD and gauges](results/fit.zip) · [Interface register](results/interfaces.csv) · [Access checks](results/access.csv) · [Calculations, assumptions and replay](methods.md)

## Read the model

1. Use the public [parts register](../../cad/parts.csv) and [BREP](../../cad/assembly.zip) in their common coordinates. Dimensions are in millimetres. +X is forward, +Y is left, +Z is up.
2. In a separate CAD session, use either transfer format from `fit.zip`. Apply `interfaces` in CSV order. Replace the 11 matching IDs exactly once and add the eight new `A32` bodies. This yields 2,041 occurrences. The design keeps the outer skin and parked arm pose.
3. Isolate one [gauge](results/gauges.csv) at a time. The 34 solids in `gauges` deliberately overlap. They represent tool space, screw withdrawal or adverse carrier positions. Never add them to installed mass or treat the gauges as printable parts.

## Digital assembly sequence

### 01 · Trace the shoulder load path

Start at `G23_tie`. Inspect its attachment to the frame, then the two `G28_R_web` parts. Their original four root screws end 33 mm short of this tie. In the alternative, each web has a local thickened foot and two screws entering from +Y. Show both washers, their seats and the blind holes before adding anything around the joint. The path continues through the ring and cup to the shoulder.

Check the interior opening from the rear of each screw. Cable, hand, fixture and wrench space need independent review. A fastener envelope establishes no usable thread rating, tightening range or fall restraint. **Do not separate the arm from a standing body.** Full removal remains a workshop task pending independent capture of body and arm, guided transfer, continuous support across the breakaway gap and a verified catch.

### 02 · Inspect wrist, elbow and shoulder as separate groups

- Show all 28 case screws before the upper channel and wrist output plate. The plate obstructs withdrawal of all eight wrist case heads. The channel traps two elbow and three shoulder heads.
- Review the 36 output screws before the outer arm covers. Check the eight cup and four web stations with both negative-Y head panels absent. The [displaced solids check](results/arm.csv) identifies the exact collisions.
- Isolate the bridge, palm and both fingers. Four modeled contacts lack positive retention geometry. Keep them as placeholders. A seated surface cannot secure the hand or a grasped object.

The access checks do not establish a complete motor insertion path, harness routing or safe release under gravity. The outer covers remain nonstructural.

### 03 · Review the tray on its own

The installed frame blocks tools even with the nearby front covers hidden. Model the following groups away from the body.

1. **Lower group, seven parts.** Inspect the yoke, both T26 beams and four root screws together, 200 mm forward of the installed position.
2. **Upper group, 21 parts.** Inspect the pan, both stringers, six nuts, six keepers and six flush screws another 40 mm up. Check the keeper nearest the yoke here. The yoke blocks it after joining. Nut insertion and independent retention still need proof.
3. **Join the groups in CAD.** Lower the upper group 40 mm and inspect all four tie screws from below. This makes a [32-body module](results/transfer.csv). The clearance check uses rigid, parallel motion without sag.
4. **Compare the insertion path.** Keep the T28 sleeves coaxial in the frame. Hide four long screws, two keeper plates and four keeper screws. Translate the module 200 mm toward −X. Check the hatch, parked cable and all four sleeve bores. Study long-screw access before restoring the keeper plates. Review the keeper screws last.
5. **Inspect the side covers.** The two T29 covers obscure the M5 heads. Examine the rings, screw seating, clocking and M4 cover retention with the corresponding front skins absent.

This sequence models clearances only. Without a load-rated guide and independent capture for the tray and loose sleeves, the transition cannot be made safely. No tray loading or loose-object handling is authorized.

### 04 · Check each wheel interface independently

Inspect the wheel pilot, split carriers, M8 face screws, M6 rail screws and caster stations. Keep the central equipment exclusion visible during the installed-tool check. It blocks all eight M8 driver stems. Clearing it is only an illustration of the access dependency.

The [wheel register](results/wheel.csv) distinguishes axial overlap, thread reserve, pilot interference and unbridged caster gaps. The [existing carrier proof failure](../../docs/evidence.md) still applies. Do not credit the casters, transfer support onto the wheels or assume a brake will hold.

## Before any later stage

Require independently reviewed drawings and verified materials, thread and tool specifications, tolerance stacks, secured wiring, guarded fixtures and redundant support. Resolve the disputed wheel thread depth with a controlled manufacturer drawing. A future mock-up would need separate approval. A powered trial would additionally require independent arm arrest, retained battery, braking and electrical fault evidence. Tray pickup, cable connection, elevator use and permitted door passage are separate unverified goals.
