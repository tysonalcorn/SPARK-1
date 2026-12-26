# SPARK-1 / L26 head and neck

**Advance only the eight relieved panel sleeves for stationary design review. Reject the geared yaw and capture trial.** The resulting digital head retains its navy and orange crown, ivory cheek pods, amber 56-emitter iris, hardware camera shutter, independently articulated gaze, antenna and compact guard. No change to the root bill of materials, public project or prior candidates. Keep all power, handling, manufacturing, procurement, capture and motion on hold.

![Fixed inspection head, trial section and real keeper section](SPARK-1-L26-section.png)

## Integrate by configuration

| File | Assembly or comparison | Mass basis |
|---|---|---|
| [table26.zip](table26.zip) | 698 bodies. Six rigid spacers on a 300 × 300 grid. Isolated tabletop geometry only. | 6.927 kg including site screws. Foundation and independent retention unqualified. |
| [stationary26.zip](stationary26.zip) | 2,162 bodies, full-width S47 final with the eight internal reliefs. Same parked L24 hardware as L25. | 6.1623 kg head including six shared fasteners. Host 107.0532 kg, modeled CG Z350.91. |
| [facings.step](facings.step) | 48-panel assembly components. [Sleeve detail](sleeves.step) includes only the eight new machined parts. | −0.303 g total relative to L25. Actual panel printing unchanged. |
| [reject26.zip](reject26.zip) | 2,178 bodies. 80H with separate emergency brake, two-sided jaws and slip-ring bracket on final S47. Research only. | 7.3962 kg head before ring body, leads and unresolved hardware. 8.3252 with 929 g unmapped local provisions, plus 200 g remote. |
| [L26.zip](L26.zip) | 2,165 bodies. Intermediate unlinked cartridge on S47 station input for access tests. | 7.2961 kg head. Superseded for link fit. |

Masses are geometric or sourced estimates. The crest of the mast stays at Z1219.2 in vehicle coordinates. The table view uses the exact L25 exterior render because all eight modifications are inside bushings. The second image cuts actual L26 bodies through Y0. The third follows a diagonal catch through an M6 axis. Right-hand views omit the head for inspection. No pass credit from images. The CAD includes functional envelopes and incomplete mating features. The overlapping uncut gear blanks are intentional for worst-space screening. The 80H housing and BFK551 exterior are new simplified checks against published facts. Vendor internals and hole templates have no representation here.

[Stationary service and assembly](SERVICE.md) · [Emergency holding and structural rejection](STOP.md) · [Cable and EE48/49 interface](LINK.md) · [BOM changes](orders.csv) · [Reproduction and input digests](REPLAY.md)

## System decision

Apply only the 16 stationary operations in [S48-delta.csv](S48-delta.csv) to either exact S47 final host. Each operation removes or reinstalls one physical item. Two additional groups describe a rejected comparison. Retire 44 old parts once, including both disputed SL09 entries. The original 530 g body and 128.153 g provisional hub stay in the stationary mass. Install 47 cartridge parts. Finally exchange one plate and add 13 link items including one unresolved rotary body. The provisional body draws from the existing ring-with-leads reserve. Resolve repeated thermal, restraint and driver provisions with systems before applying any reserve to an integrated host.

The comparison adds 1.233935 kg above the sleeve-only head. The largest contributors are the 1.25 kg actuator, 831 g keeper crown, 680 g separate brake, 407 g plate and 380 g steel wheel blank. The 630 and 714 host calculations in [mass.csv](mass.csv) deliberately retain the two signed S47 mass bases, including loads and their existing allocations. The observed mass change is independent of base selection. The 714 linked trial is 108.287 kg at Z357.39 before new reserves. The 630 is 105.731 kg at Z362.95. No drive, stability, caster, threshold, elevator, reach or door qualification follows.

For continuous yaw, the practical next gate is a supported actuator system with a documented energy and engagement envelope at the actual duty, isolated emergency control and a mechanically distinct rated retention path reaching a verified support. Keep the through-bore and lateral exit. The geared add-on fails the loaded review, so further minor reshaping of its keeper would have little value. The stationary eye remains the independently reviewable assembly.
