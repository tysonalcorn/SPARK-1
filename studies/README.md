# SPARK-1 research studies

**S30 remains the parked reference. S31 is rejected for installation. All studies have digital checks only. No fabrication, assembly, servicing, lifting, charging, powered testing or operation is approved.**

The [parked assembly](../docs/assembly.md) stays unchanged. Each study uses that reference independently. Part counts and masses overlap. Keep alternative parts, tools and clearance gauges out of the installed model.

| Study | Digital evidence | Decision |
|---|---|---|
| [L8 head and keeper](../hardware/head/h48/l8/README.md) | The parked replacement clears the sampled body interfaces. The restraints obstruct rotation. A shared interior witness disproves the zero overlap at +1° yaw. The low-rise corner misses full pin engagement by 0.12 mm. | Keep both axes locked. Independent support, capture and current protection remain unresolved. |
| [EE31 fixed battery](../hardware/electrical/fixed31/README.md) | The staged electrical case fits its current screen at 25.6 V and fails at 24 V. The upper tools clear with the panels removed. The lower straight tools remain blocked. | Keep power isolated. Charger compatibility, hardware exclusion and anchorage remain open. |
| [G32 shoulder, tray and wheels](g32/README.md) | Seventeen screw withdrawal collisions reproduce. The revised sleeve has 0.220 mm radial clearance and loses 10.51% bending stiffness. Wheel screws lack bottoming reserve. | Fit study only. Require independent support and a verified assembly sequence. |
| [S31 direct load path](s31/README.md) | Ten rear clashes, blocked tools, a failed wheel bolt comparison and high estimated bearing pressures preclude installation. | Reject installation. The [load analysis](s31/loads.md) records the restraint assumptions. |
| [R31 independent review](../validation/review31/README.md) | Separate checks and a limited overlay test the four proposals. The [mechanical review](../validation/review31/mechanical.md) covers access and seating. | Preserve the failed cases. The overlay does not establish a working vehicle. |

## Multi-floor survey benchmark

The [survey goal](../README.md#site-survey-benchmark) calls for autonomous room-by-room capture across authorized floors. The operator sets the permitted rooms and capture consent, can stop the mission, and approves export. Future software would plan and trigger scans, check quality and coverage, revisit permitted gaps and report missed or inaccessible rooms.

These studies establish no autonomous capability. Before a mission, verify endurance under motion and sensor loads with a safe return reserve. Check LiDAR and RGB-D sightlines, timing, floor localization through elevator transitions, room attribution and safe stopping around people and obstacles. Use supervised mockups to qualify normal elevator buttons and sill crossing, arm reach, contact force and release on unlocked doors. Never bypass access controls, use emergency elevator controls, wedge a door or obstruct egress. Allow normal closure and latching.

## Bill of materials

Use the [living BOM](../BOM.csv) and [current summary](../README.md#bill-of-materials-bom) for the parked baseline. The alternative study lists overlap with installed items. Never add their subtotals to the baseline. Missing prices remain unknown. No line is released for procurement.

## Replay and sources

Check the [file inventory](../FILES.csv) and [checksums](../SHA256SUMS), then run the [parked checks](../validation/README.md) and [independent comparisons](../validation/review31/README.md). The [input digests](../validation/review31/inputs.sha256) include the corrected [G32 methods](g32/methods.md). At 0.20° roll the [tray data](g32/results/tray.csv) leave 0.021033 mm before manufacturing error or deflection. Use a scratch copy for generators that overwrite outputs.

The [MIT license](../LICENSE) covers original project work. [Third-party notices](../THIRD_PARTY_NOTICES.md) apply. The L8 PDF is an original digital CAD review guide. Supplier documents, software dependencies, fonts and printer profiles remain external. See [L8 provenance](../hardware/head/h48/l8/PROVENANCE.md), [EE31 sources](../hardware/electrical/fixed31/sources.md), [G32 methods](g32/methods.md) and [S31 sources](s31/sources.md).
