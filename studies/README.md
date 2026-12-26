# SPARK-1 research · R49 and R49L

**Design review only. Keep the robot isolated and all motion locked.** The parked S30 reference and the [canonical BOM](../BOM.csv) are unchanged. There is no approval to order, fabricate, assemble, lift, charge, service, power or operate any configuration. All cited clearances, loads, slices, duty cycles and schedules are digital studies.

## Start here

[Compact file index and recovery guide](r49/PUBLIC.md) · [All logical files](r49/sources/members.csv) · [Packed asset checksums](r49/storage.csv)

Each new STEP and BREP file is inside an ordinary ZIP at its original name plus `.zip`. The two largest S45 images each use two consecutive binary parts. To recover the 42 assets alone from this branch, run the following from the repository root, with a new output directory.

    python3 -B studies/r49/restore.py --assets ../SPARK-R49-assets

The [full replay](r49/PUBLIC.md) also restores the shared paths and all seven frozen archives. Read the engineering notes in the restored folders for their original relative links.

## What the designs show

[![S45 parked exterior with passive caster study](s45/results/S45-L23-exterior.png)](s45/results/S45-L23-exterior.png)


| Study | Evidence | Decision |
|---|---|---|
| [S45](s45/README.md) and [L23](../hardware/head/h48/l23/README.md) | Same passive caster assembly, 2,013 native solids and 2,011 visible. The 48-inch measurement is to the mast. | Keep the silhouette. The narrower neck applies at the waist. The cover shelters about 476 of 873 mm of cable. Early setup clears at sampled positions. Seventeen late positions interfere. |
| [G45](g45/README.md) | Separate L22 comparison with drive modules and revised gripper. | No verified wheel load sharing, braking, autonomous door passage or USB connection. The 250 g full-extension sample can exceed the 30 N·m comparison when its actual center is included. |
| [EE46A](../hardware/electrical/ee46a/README.md) | Earlier head and two provisional roller snapshots. The 20 kg drive allocation has no fitted traction supply. | The protected bay fails. Reserve equipment and retention before further wheel changes. The 42 V peak cases yield 39.63 and 39.19 V against 40 V. Three warm hours remain conditional. Four stressed hours and uninterrupted multi-floor coverage fail. The alternative survey schedules require attended stops and favorable voltage. |
| [L24](../hardware/head/h48/l24/README.md) | Updated inspection panels on S45. The [rotor correction](r49/inputs/SPARK-1-L24-G46.csv) is already in the 6.080 kg model, which reaches 7.009 kg with allowances before remote hardware. | Retain the panel concept for revision. The first millimeter needs guidance, and the driven stage lacks independent arrest. |
| [Independent R49](r49/DECISIONS.md) and [R49L addendum](r49l/SPARK-1-R49L-HANDOFF.md) | The companion reports distinguish nominal fit from installed load paths, maneuvering and tolerance. | The addendum takes precedence on L24 mass and service. All safety holds stand. |

## Corrections to carry forward

* **One brake kit, two mass cases.** Kendrion’s [catalog p. 8](https://www.kendrion.com/fileadmin/user_upload/Downloads/Brochures_and_Flyers/Industrial_Brakes/brochure-spring-applied-brake-servo-slim-line.pdf#page=8) gives 530 g with the hub and 100 ms opening. The [manual p. 42](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes/Operating-Instructions-spring-applied-brake-servo-slim-line-BA-SL-500..A00-01-2023.07.pdf#page=42) gives 530 g without it and 50 ms. Carry the 128.153 g uncertainty and slower opening pending confirmation. With the 3.685 g rotor revision counted once, retain **103.017 or 103.447 kg** for planning. The lighter 102.889 or 103.319 kg alternatives use the brochure assumption. The 4 N·m conditioned minimum falls below the 4.24 N·m modeled rotating-only shock demand and the 19.77 N·m upper case.
* **Support and entrapment.** L24’s 148 sampled nominal removals and 40 driver checks clear. Adding drift in the first 1.5 mm produces 23 binds in 80 checks. The centered Ø1.6 mm probe reaches the moving clamp at +0.61 mm axial opening. The lifted battery tray also lacks demonstrated support and an independent catch.
* **Packaging.** All 22,831,114 box positions fail in each of three scenes. Even with service tool gauges omitted and installed obstacles retained, the revised model still offers 57.5 mm of axial space for the smallest 87 × 87 mm section against 252 mm needed. Curved solids and alternative layouts require a separate check.

Start with the [source and replay guide](r49/PUBLIC.md) for the exact target of every shared file before using the frozen Markdown links. Historical status, release and submission wording describes each snapshot at its creation. [R48](https://github.com/tysonalcorn/SPARK-1/tree/c4f210eb489f3f927f8636acbfae4317d58f45b8) remains an independent research branch. None of the pictures represents a validated mobile robot.
