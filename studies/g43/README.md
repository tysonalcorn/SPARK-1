# SPARK-1 · G43 mechanical decision

**Keep the mobile build on hold.** [Start with the exact Hermes model and updated L21 mass check](hermes.md). The 48 V H5M11-R148V manual gives a chassis center of gravity of 103 mm. With the lighter neck, N60 pack and a 500 g object at shoulder height the 105.79 kg assembly reaches an estimated 305.6–316.7 mm against 300 mm guidance. Even the narrower B60 has an adverse estimate of 310.9 mm. The powered emergency stop and freely pushable normal shutdown are distinct states. Sudden power-loss behavior and mounting moments remain unresolved.

[Arm force check](arms.md) shows the elbow exceeds its 9.6 N·m catalog comparison in all 37 partial pull poses with a 250 g palm and grip allowance. A stationary 5 N mock button and separate 500 g static hold remain future design questions. The full-duration electrical comparison also fails when previously unallocated active yaw demand is included.

![Updated 48 V comparison](hermes.png)

**Earlier screening comparison below.** These alternatives share the older L20 neck and a deliberately incomplete arm budget. Their purpose is comparing platforms at equal scope. Use the L21 ledger above to decide the current integration question.

![Balance and handling comparison](comparison.png)

### Earlier mass comparison

| Comparison | Gross planning residue in kg | Decisive issue |
|---|---:|---|
| Neobotix MP-400 | 5.45 | R46 reproduced. The standard payload rating applies to the top plate. No corresponding profile-clamp rating was established. |
| SLAMTEC Apollo 2.0 | 35.21 | Attractive mass, but the partial assembly already puts CG at 307–319 mm against 300 mm recommended. |
| 48V Hermes | 15.35 | Shared power falls short in the adverse case. A 357 mm reserve intersects 248 retained occurrences, including the tray. |
| Robotnik RB-1 BASE | 15.17 | Its 50 kg upper rating governs even with a lighter base. Brake and mounting data remain insufficient. |
| Two IDEC drives with two support casters | 34.76 | Includes a **hypothetical** 12 kg lower structure and controls. The matched sill screen fails at every realistic added-load band. |

Rows are mutually exclusive. [Budget](results/budget.csv) uses the smaller of the catalog upper rating and the remainder at 110 kg gross, with no whole-system rating for the custom chassis. The included partial upper comprises a 2,880 Wh payload source, neck, three bare actuators, adapter and partial torso. Residue still has to cover the rest of the arm, tray, full skin, electronics, cables, restraint, actual interfaces and growth. These are mass comparisons, never lift or payload ratings. [Calculation details](mobility.md) include the separate OEM power and CG screens.

### What can advance

1. **Mobility research** — obtain version-specific restraint, drive and protective-field evidence before any detailed design. Compare the unaltered Apollo on mass and the 48 V Hermes on electrical headroom, first empty and then with a low, separately qualified 5 kg inert fixture. Preserve the approved 48-inch visual target, usable tray, expressive head, one useful folding arm and separate payload power requirement for the eventual vehicle. The pilot would omit the custom upper and all contact tasks.
2. **Workshop review** — [the holder comparison](service.md) replaces loose M8 retention with a defined shoulder and spacer. One blocked screw is accessible only before panel closure. No home tooling release. The preferred deliverable is a witnessed dimensional and retention report from a shop before any consideration of a supported, captive subassembly.

Continue to treat autonomous authorized multi-floor survey, normal unlocked-door passage and closure, ordinary elevator buttons and owner-enabled USB-C handling as separate goals. No motion with a deployed arm or cable, access bypass, emergency controls, door obstruction or use of a robot as an egress aid. A failed approach leaves the area inaccessible. No site use, export, application software, power, procurement, printing or fabrication is approved.

[Modular drive screen](module.md) · [Excluded cost comparisons](delta.csv) · [Independent audit and replay](replay.md). All included design and calculation work is original MIT material. Third-party names and specifications identify candidate hardware only. Linked supplier materials retain their own rights.
