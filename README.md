# SPARK-1

**Socially Perceptive All-Purpose Robot Kit**

**An open-source companion droid designed for home assembly.** One amber eye, a folding utility arm and a cargo tray, all on wheels. The model stands 48 inches (1.22 m) to the antenna tip and 1.14 m to the crown.

[![SPARK-1 in the same pose twice. Ivory panels and navy wheel pods with orange accents on the left, exposed metal frame and folding arm on the right.](docs/images/spark-1.jpg)](docs/images/spark-1.jpg)

*Same camera, same scale. On the right, the outer panels are hidden so you can trace the structure from wheels to head. Both views are CAD renders.*

> [!IMPORTANT]
> **Engineering preview only.** The complete robot has not been built or physically qualified. The frame and wheel carriers fail critical load cases. Braking, arm support after power loss, battery retention, electrical protection and guarding remain unresolved. Do not use these files to fabricate, assemble, lift, energize or operate a robot.

[Explore the CAD](#explore-the-design) · [BOM](#bill-of-materials-bom) · [Planned uses](#planned-uses) · [Roadmap](#roadmap) · [Contributing](#contributing)

## Current engineering status · December 26, 2026

The latest independently reviewed engineering is **[R68](https://github.com/tysonalcorn/SPARK-1/tree/research/r68-reviewed-studies/studies/r68)**. The CAD, BOM and renders on the main branch are a coherent **parked S30 reference**, not the latest integrated prototype or an order list. Ongoing research is published separately so incompatible experimental parts are not mixed into that reference.

| Workstream | Latest reviewed result |
|---|---|
| Chassis | Keep the 629.7 mm (approximately 25-inch) width. A 28-inch alternative improves the modeled worst wheel-loss margin by only 2.15 mm while losing 39.56 mm of doorway clearance per side. |
| Wheel modules | S63-P's inboard service interface and G66B's integrated wheel packaging are under study; independent load-side braking, retention and combined tolerance checks remain open. |
| Head and expression | Keep the independently moving camera/LED eye, expressive antenna and continuous-yaw goal. Powered yaw and independent restraint are not yet qualified. |
| Battery and survey | G66B's three-hour mixed-use model is short 75.52 Wh of traction energy; a 24-room multi-floor survey reaches modeled reserve after about 125 of 469 minutes. Larger packs, independent retention and safe controlled stopping remain under review. |
| Home assembly | 26 exterior panels have current offline Creator 5 Pro plate records. Actual print, fit, loading and assembly still require validation. |

**Current BOM and price comparisons:** [R68 cost reconciliation and alternatives](https://github.com/tysonalcorn/SPARK-1/tree/research/r68-reviewed-studies/studies/r68#alternatives-and-cost-boundaries) · [Home-assembly scope](https://github.com/tysonalcorn/SPARK-1/blob/research/r68-reviewed-studies/studies/r68/report/home68.md) · [Reviewed source register](https://github.com/tysonalcorn/SPARK-1/blob/research/r68-reviewed-studies/studies/r68/scope.csv).

S63-P with supported L42 (parked only) is $12,984.56–15,614.56 plus CNY 9,116 and EUR 3.70 in partial installed-cost references, with 55 unresolved rows. G66B with L44 is a separate conditional comparison: $7,556.31 plus CNY 9,116 purchase references are included in its $13,555.25–20,345.25 partial installed estimate; 85 entries remain unresolved or shared. Do not add these alternative estimates together or treat them as complete supplier quotes. The main [BOM](BOM.csv) remains the traceable S30 baseline until a coherent new assembly and purchasing register are independently reviewed.

[Browse all research branches](https://github.com/tysonalcorn/SPARK-1/branches) · [Latest published review and replay instructions](https://github.com/tysonalcorn/SPARK-1/blob/research/r68-reviewed-studies/studies/r68/report/REPLAY.md). No procurement, fabrication or powered operation is released.

## What it takes to move a small box

A 250 g box sits on the tray. Can SPARK-1 put it on a table and fold its arm away without moving its wheels?

In an earlier single-plane arm simulation (G23), the fingers closed around a 40 mm wide box. The arm lifted it clear of the rim, reached forward and lowered it onto a 714 mm high table. Even after letting go, the fingers needed room to withdraw without hitting the box. That last step changed the return path. The parked S30 assembly has a revised arm. Grip strength, balance and safe stopping still need physical proof.

## An expressive eye

[![The head with and without its dome, showing the amber eye carrier, neck supports and antenna.](docs/images/eye-module.jpg)](docs/images/eye-module.jpg)

*The eye sits on its own articulated carrier. The idea is to let SPARK-1 glance toward a sound before the whole head follows.*

An LED iris and a moving antenna would let SPARK-1 signal attention without speaking. The design calls for head tilt, full 360° rotation, a speaker, a directional microphone array and physical privacy controls for the camera and microphones.

## A metal frame under a printed shell

[![Four CAD views show the frame, tray and drive, arm and head, and complete shell.](docs/images/assembly.png)](docs/images/assembly.png)

*Four layers of an earlier assembly study. The current model uses different frame joints. The installation order remains under review.*

Bolted aluminum rails and metal plates carry the loads. A low battery compartment leaves room for electronics above it. The nonstructural panels fasten to metal backing so a builder could replace a damaged section without reprinting the body. Some precision metal parts may require a machine shop.

The target printer is a **Flashforge Creator 5 Pro** with a nominal 256 × 256 × 256 mm build volume. The [print study](print/README.md) covers 62 candidate meshes and earlier offline slicing results. Printed fit, strength and tool access remain open.

## Planned uses

| Role | Goal |
|---|---|
| Companion | Carry small items indoors, respond to a voice and turn toward the next task. |
| Site survey | Autonomously navigate an authorized multi-floor building, use ordinary elevators, open unlocked doors to permitted rooms and capture a consistent floor-by-floor 3D survey using depth sensing, lidar and cameras. In the future, SPARK-1 itself should plan, trigger and verify capture, with the operator setting the survey scope and controlling access and export. |
| Workstation assistant | Connect, remove and stow a short USB-C cable for display, keyboard and mouse assistance on a compatible, owner-authorized computer. Keep controls and data export off until physically enabled. Prevent driving while connected. |

### Site survey benchmark

The target is a complete survey mission across multiple floors of a building, not a single-room scan. Starting from an authorized survey area, SPARK-1 should:

1. Navigate corridors and map its position on each floor, avoiding people and obstacles.
2. Use ordinary elevator call and floor-selection buttons to travel between floors, maintaining its location across the transition.
3. Open unlocked doors only where access is authorized, enter and scan accessible rooms, then exit without obstructing the doorway or preventing normal closure and latching.
4. Plan and initiate its own captures, check coverage and data quality, revisit missed areas where permitted, and assemble a floor-by-floor map, room-linked imagery and 3D survey data for export.
5. Report rooms or areas it could not safely or lawfully access instead of attempting to bypass access controls.

The operator defines permitted survey areas and capture consent, can stop the mission, and approves export. Autonomous capture and building navigation are future software goals; elevator use, door manipulation, localization, collision avoidance, and survey completeness must be independently validated before real missions.

## Bill of materials (BOM)

[Order groups](procurement/orders.csv) · [Price inquiries](procurement/inquiries.csv) · [Workshop estimates](procurement/allowances.csv) · [Engineering register](BOM.csv) · [How to read and update](docs/bom.md)

**Parked S30 · $5,662.66 in partial purchase references.** Of 193 potential order groups, 76 have catalog or historical prices, 9 have a specific part and quantity for a price inquiry, 107 need specification or compatibility decisions, and one has a filament estimate. No supplier contact or purchases. The complete vehicle cost remains open.

| Vehicle orders by owner | Reference USD | Priced groups | Price inquiries | Specify first |
|---|---:|---:|---:|---:|
| Frame, shell and tray | $740.88 | 9 | 0 | 31 |
| Drive and carriers | $10.62 | 1 | 3 | 4 |
| Arm and gripper | $2,266.51 | 10 | 1 | 1 |
| Power | $1,342.92 | 6 | 1 | 5 |
| Compute and survey | $907.92 | 6 | 1 | 7 |
| Head and audio | $383.86 | 43 | 3 | 59 |
| Computer assist | $9.95 | 1 | 0 | 0 |

[Sourcing checks](procurement/sourcing/README.md) found $34.46 in comparison prices for two of those nine items. These comparisons remain outside the subtotal. **Separate allowances.** [Printing](procurement/filament/README.md) covers 62 candidates in nine estimated spools for $197.91. [Fabrication](procurement/README.md) models $9,196.34 for selected materials and operations across 15 lots. These planning scenarios exclude unquoted work, shipping, tax and testing. The charger and test equipment have separate scopes.

The 591 vehicle entries include [248 review rows](procurement/review.csv). Of these, 138 go to fabrication, 11 to printing, 38 belong to other items, 2 describe finishes, 51 identify possible purchases and 8 require engineering or service decisions.

All 712 lines and 2,033 [CAD records](validation/bom-occurrences.csv) remain traceable. The [open requirements](procurement/requirements.csv) include load arrest and gripper sensing. **Procurement, fabrication and operation remain on hold.**

## Explore the design

This snapshot shows one parked configuration, **S30**. Start with the view that interests you.

- **Geometry.** Use the [2,033-body register](cad/parts.csv) to find a part. Open one of [eight STEP modules](cad/step/) at its original coordinates or inspect the [complete BREP](cad/assembly.zip).
- **Engineering.** Compare the [frame section](docs/frame-section.png) with the [load calculations](tools/loads.py) and [results](validation/).
- **Printing.** Match a panel to its archive using the [mesh index](print/index.csv). The files contain no printer commands.
- **Tools.** Review the [geometry checks](tools/check.py) and [STEP exporter](tools/export.py).

Review [assembly dependencies](docs/assembly.md), [structural evidence](docs/evidence.md) and [replay instructions](validation/README.md). [FILES.csv](FILES.csv) indexes the snapshot and [SHA256SUMS](SHA256SUMS) covers the payload and index.

## Roadmap

1. Resolve the structural and safety issues above, starting with how the frame carries wheel and arm loads.
2. Check each module in a guarded fixture before considering integrated trials.
3. Develop Raspberry Pi software for motion, perception, speech and operator controls, progressing toward autonomous multi-floor navigation, room access, capture planning and coverage verification. Keep the emergency stop independent of application software.

The current tools support engineering review. Robot control and companion applications are still planned.

## Contributing

A reproducible clearance check, a simpler service sequence or a missed failure case would help. In an issue or pull request, name the part, describe your assumptions and distinguish simulation from physical evidence. Share only material you have the right to publish.

## License

The [MIT License](LICENSE) covers original SPARK-1 work. The [third-party notices](THIRD_PARTY_NOTICES.md) describe external tools, rights and exclusions. These illustrations use original project geometry, including simplified shapes for purchased equipment.
