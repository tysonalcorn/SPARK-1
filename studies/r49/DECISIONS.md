# SPARK-1 • R49 independent review

**Keep S30 parked. No procurement, fabrication, installation, lifting, charging, service, powered trial or survey operation is approved.** The reviewed inputs are the exact S45, L23, G45, EE46 and EE46A research packages in [inputs.csv](inputs.csv). The scripts rerun geometry, data and calculations offline. There were no hardware tests.

## Decision for the next revision

Retain the S45/L23 exterior. Reallocate the power bay before changing more wheel offsets. Require the traction source, two mount planes, wheel service, protection, ventilation, connectors and a continuous installation path in one native layout. [The largest axial space](architecture.txt) for the smallest tested 87 × 87 mm section is only **57.5 mm against 252 mm required** in the revised conservative boxes, even with the tools removed. A different topology is needed within this model. Check actual curved volumes before excluding the lower bay altogether.

Preserve the ledges and metal webs and make two load paths explicit. First, the head needs an independent metal pickup and a separate catch. Use a guard attachment that can unload and disengage from its clamping surfaces before guided withdrawal. Second, the power cartridge needs positive support **under the tray** through the transition, with a second foundation and a captive, monitored anti-runback mechanism. The existing towing pin does not demonstrate that support. Check one failed attachment and loss of a support before relying on either concept.

The most useful next arm benchmark remains a supported 100–250 g short tray transfer. Retain the ordinary unlocked-door, normal elevator, USB-C self-plugging and autonomous multi-floor survey goals as separate qualification cases. No tests on real doors, elevators or computers follow from these calculations. Preserve authorization, physical privacy controls, default-off user assist, independent stop, accessible egress and operator-approved export.

## Keep the configurations separate

| Evidence | Actual geometry or ledger | What it means |
|---|---|---|
| S45/L23 + W45 | 2,013 native, 2,011 visible. B60 + 500 g challenge gives 63.038 kg at Z465.74 mm. | This is the rendered study with G44 and unbraked caster hardware. It lacks a demonstrated rolling platform. |
| G45 overview | 1,985 solids, preceding L22. | Four new wheel modules and a revised hand study. Use the separate [arm](arm/findings.md) and [drive](wheel/findings.md) results. |
| S45/L23 + G45 lower comparison | 2,013 − 140 + 50 = 1,923 solids, 98 nominal pairs clear. G45/N40 planning ledger with L23 is 100.990 kg at Z350.91. | The alternative wheel geometry and the mass projection have different pack assumptions. No release or fully assembled N40 fit. |
| EE46 | 2,024 solids, including 40 old N9 details and no J23 shells. L23 middle adjustment gives 97.152 kg at Z344.91. | The head duty and mass overlay is numerical. The H20 upper drawer and the assumed separate traction equipment are not both installed and qualified. |
| EE46A sensitivity | 2,010 bounds in a working G46 offset study. H20 + provisional L24 retains 103.013 or 103.443 kg with the extra hub gauge. | The later rotor and catalog-only hub give 102.889 or 103.319 kg. The 20 kg lower allowance includes an unlocated supply. No definitive G46/L24 assembly inferred. |

## Critical new findings

* **Guard.** A 0.01 mm common X shift binds two post seats. A 0.41 mm differential lift binds one seam in either direction. A Ø1.98 mm external probe reaches the inner clamp at Z979.70 in all four tested headings. Keep rotation disabled and redesign the interface. See [appearance and sequence](INTERFACES.md).
* **Drawer.** The raised-transfer clearance is also a physical gap. The model does not contain a carriage supporting the commanded lift. Loss of the inner runners leaves the moving center outside the projected supports from 0 through 171 mm travel. See [power and retention](POWER.md).
* **Wheels.** Load concentration defeats the 23.6 N·m screen even in the lower mass EE46 comparison. Bound actual load sharing, prove a second mount plane and test loss of support, split friction, stopping and yaw before claiming mobility.
* **Arm.** At 250 g and full level extension the sample center shifts the calculated demand from 29.989 to 30.078–30.079 N·m against a 30 N·m rated-speed comparison. The 5 A screen already fails. At a modeled 22.2 N pull the remaining downward budget is about 1.20 N. A 1° yaw of the cable handle alone creates about 22.20 mm³ interference per jaw.
* **Energy.** Use [EE46A](power/EE46A.md) for the corrected duty and peak comparisons. Warm three-hour energy is plausible on two supplies. Four stressed hours and the uninterrupted 24-room objective fail. Neither 42 V peak meets the 40 V minimum. Charger identities, voltage sag, grip current, yaw heat and power-failure restraint remain open.

Reproduction and source boundaries are in [COMMANDS.md](COMMANDS.md). The read-only [R48 comparison](branch.txt) matched every file and directory object, with the unchanged public main as sole parent.

