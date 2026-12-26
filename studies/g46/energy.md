# Low power bay trade

![Two metal shelves on transverse supports and a dimensional split-cover study](results/saddles.png)

**Different architecture, restricted value.** The earlier integer search found no protected lower drive-pack placement across 22,831,114 axial and transverse translations. R49 found only 57.5 mm uninterrupted at an 87 × 87 section versus 252 mm needed in the original bay. No wheel offset is changed here. Moving four smaller modules to independent outboard saddles preserves the center D24 space, current overall width and the useful tray. This makes a genuine fit comparison possible at the cost of heavy elevated side hardware. Keep the original sculpted pods as the visual baseline. The smooth packaging caps above show the additional volume. They are not a substitute exterior or an approved part.

## Catalog screen

[Power-Sonic PSL-SC-1290](https://www.power-sonic.com/wp-content/uploads/datasheets/psl-sc-1290.pdf) lists four series connections, 12.8 V, 9 Ah, 115.2 Wh, 15 A continuous, about 100 mΩ each, and F2 terminal, SKU LIC1290. Four would provide 51.2 V nominal, 9 Ah and 460.8 Wh. The document and catalog listings vary in capacity and reported mass. The public sheet pairs 2.2 lb with 1.3 kg. Retain 1.3 kg for this version pending confirmed exact FR/F2 data. Physical stock is unknown. The [US reference](https://southernele.com/power-sonic-psl-sc-1290-f2-12-8v-9ah-deep-cycle-lithium-battery/) is $242.99 per F2 listing or $971.96 for four, excluding mounting, supervision, isolation, charging, tax and freight. There is no release for robot traction, regenerated current or a series charger. Series permission alone does not establish these.

[Bioenno BLF-4810A](https://www.bioennopower.com/products/48v-10ah-lfp-battery-black-a-pvc-pack) is a 48 V, 10 Ah, 5.1 kg PVC alternative with PP45, 480 W listing and nominal 12.6 × 4.7 × 3.1 in body. Both central and offset checks collide even before protection. See [bay intersections](results/bay_fit.csv). No substitution.

## Station and load path

Each 151 × 65 × 99 mm unit is represented at the full upper dimensional tolerance, **152 × 66 × 101**. Axes at X±81, |Y|217.5, Z259.5. Two modules per side. Floor and partitions span X±165, |Y|177–258, Z205–312. The 23 mm terminal space above Z310 is an explicit exclusion. Bare gauges clear the original crowns, but the original terminal and shelf models give eight hits. [Revised covers](results/fairing.step) use two 219.2 × 99 × 151.5 mm halves per side, 1.6 mm central seam, Z350.5 top, 15.7 above the old high point. Tangent transitions, vent, service access and positive attachment to metal remain open. Do not print just because the box is compact. There is no verified plate, material, toolpath or printer release.

[Side pack](results/side_pack.step) includes two modified G46 rails, four metal support arms, two relieved skin panels, trays, comparison fasteners and top reserve. The front saddle remains short of the main tray plane. Retire the earlier six upper wheel crowns and their sweep trim for this study. Two W9 side flashes still cross the outward sweep by **5,953 mm³ per side** and must be demounted or re-integrated with the cover. Do not suppress them without accounting for that service dependency. Front and rear wheel doors stay. Preserve all moving wheel clearances.

- Brackets changed from X−57/+57, which cut each rear skin into two pieces, to **−41/+57**. The 11 mm tall arm tongue starts at Z158. The revised layout clears before relief. The optional local tool openings leave one solid per side, removing approximately 137 mm³ each.
- Eight M6×25 screws attach the supports to the metal rails at Z171 on a 30 mm pitch. The 12 mm grip leaves 13 mm geometric thread engagement, 3 mm blind depth reserve. No load goes through printed trim. The seated [162 overlap comparisons](results/rack_fit.csv) clear. Eight M4×12 conical screw gauges at |Y|191 and 245 retain the shelves, 9.2 mm nominal purchase after the 2.8 mm grip. Verify actual cone geometry, locking, head clearance and alloy threads. The case has just 1 mm floor gap for insulating support.
- [Illustrative one-support loss](results/saddle_load.csv) at 5.5 kg per bay, 3 g and factor 1.5 gives 243 N, 21.72 N·m, 89.8 MPa and 0.63 mm in the straight section. At 6 g these become 485 N, 43.45 N·m, 179.5 MPa and 1.26 mm. A 5 kN illustrative preload plus full prying on one remaining M6 gives 8.66 kN equivalent at 6 g. That is a screw-only screen. An asymmetric module, plate buckling, root fillet stress, simultaneous wheel reaction, torque retention and terminal impact are unresolved. No credited top restraint or independent catch.
- Preassemble on a qualified bare rail fixture with P9, W9 and covers absent. [Twenty near pairs](results/rack_fit.csv) clear on the bench. Eight late M6 tools hit both the P9 rail and W9 door. The shelf vertical M4 approach is only for an empty carrier with the pack independently supported elsewhere. The continuous lateral prism to |Y|505 clears only after removing the relevant upper cap and flash, with a registered receiving support, isolated service disconnect, retained plugs and supported lead slack still required. A loose module cannot be slid from the shelf through the vertical side wall.
- Only inert dummies belong in the next shop study. Prove a reversible cold sequence with anchored dual support and a secondary metal catcher, positive restraints in all directions, guarded terminals, remote isolation, precharge, discharge verification and protected storage. No reliance on adhesive, lid friction, energized extraction or a human supporting the load. Leave H20 payload and traction routes distinct.

The 8.985 kg gross alternative includes 5.2 kg of battery gauges and the new upper covers. Rail and relief changes and retired cover mass are not credited as savings. If this mass displaces part of the existing 20 kg bay reservation, 11.015 kg remain for the unassigned pieces. At 104.066 kg the planning Z moves from 343.84 to 348.26. Without substantiated replacement credit the same assembly would reach **113.052 kg**, failing the 110 kg comparison. Require an item-by-item reconciliation before allocating this option.

## Endurance and duty are distinct gates

[EE46A cases](input/g46_energy.csv) are the reference for the payload side, including the conditional L24 brake release. [Split comparison](results/split_energy.csv) applies 75% usable and 80% dispatch once, giving 12 Ah of H20 payload and 276.48 nominal Wh on the separate series traction path. Use the 42 V low case for H20 with 3 W growth. The traction column takes the EE46A energy demand unchanged. That favors the smaller pack because it omits new conversion and I²R differences.

| Scenario | H20 payload required | Separate drive required | Energy decision |
|---|---:|---:|---|
| Mixed warm 3 h | 9.26 Ah | 210.19 Wh | Both arithmetic screens pass |
| Mixed warm 4 h | 12.28 Ah | 280.96 Wh | Both fail |
| Mixed stress 3 h | 13.72 Ah | 356.65 Wh | Both fail |
| Survey 469.38 min, uninterrupted | 30.01 Ah | 569.54 Wh | Both fail |
| Three scheduled legs, highest warm leg | 12.30 Ah | 227.01 Wh | H20 fails |
| Six scheduled legs, highest warm leg | 8.02 Ah | 142.11 Wh | Energy possible only with repeated attended cold service or proven recharge |

At 52 V the highest of three warm legs requires 9.87 Ah. That does not establish a guaranteed discharge curve. Three or six legs incur restart overhead and charge time in addition to the nominal route. Six legs are a staging alternative, not completion of the autonomous building mission. No spare pack count or charger is included. Protect operator access, stop and consent, allow normal door closure and report inaccessible rooms.

**Instantaneous hold.** EE46A estimates 39.633 V at 13.52 A and 39.185 V at 16.50 A on the weak payload path, failing 40 V. Four 100 mΩ modules at 15 A lose about 6 V and dissipate about 90 W before external connections. At 44 V open circuit this leaves 38 V. The [sag table](results/split_sag.csv) uses 40 V only as a comparison. Confirm actual drive limits, charge voltage, surge coordination, single BMS opening under regen, brake engagement upon supply loss and fault containment. There is no authorized charge or motor configuration.
