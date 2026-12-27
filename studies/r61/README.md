# SPARK-1 · R61 engineering review

**Digital research only. No approval for purchasing, printing, assembly, charging, operation or autonomous passage.** The [parked S30 reference](https://github.com/tysonalcorn/SPARK-1/tree/111f0800b9665d278829ec153df25a1536158e7b) and its BOM remain unchanged. Prior verified [R60 evidence](https://github.com/tysonalcorn/SPARK-1/tree/192e1ec2c2fda8711138abf17a6a5d2673b2a43b/studies/r60) is separate.

## Recommendation

Preserve the 629.7 mm width, 630 mm length and 1,219.2 mm overall mast height. Keep the sculpted wheel pods, folding arm, tray and continuous head with independent camera and expressive gaze. The most useful next decision is whether a low commercial base can carry the upper assembly **with independently documented stop behavior and an accessible rated mounting interface**. XINK 100M is first in line for that information. If its manufacturer cannot substantiate the fit, payload moment or fault response, keep the four-drive custom envelope and prioritize an output-retained module. Neither path currently qualifies.

| Decision | Independent result | Consequence |
|---|---|---|
| [Base, attachment and stopping](report/ARCHITECTURE.md) | M56 fits in the revised body nominally after extensive changes. At 1.9 mm extra per side it hits four caps. The 112.132 kg total needs 8.415 kg in conditional retirements. | Require signed dimensions, anchors, documented top loads, unpowered arrest and independent separation support. |
| [Wheel bridge](report/wheel61.md) | 150 × 50 mm, 1.5 mm expanded, clears the pod by 1.648 mm. A 165 mm trial meets the rear cover. A separate 12.7 mm lip on a 2% grade leaves at most 9 of 27 opportunities under optimistic redistribution and zero with the modeled beam. | Keep the current width. More torque alone cannot supply missing traction or prevent yaw under asymmetric braking. |
| [Industrial battery and receiver](report/fit61.md) | All 95,088 low-bay cells fail the specified air envelope. The bare-pack rear witness occupies the proposed charging receiver. | Do not assume the battery, receiver and commercial base coexist. |
| [Duty and charging](report/ENERGY.md) | Two equal-share modules can cover the modeled three hours, but not four. The 24-room example consumes 4,236 Wh versus 1,634 Wh usable. | The uninterrupted survey fails. Return and recharge is an unqualified mission alternative. |
| [Head and removable panels](report/COWL.md) | Four split cowls clear a nominal service path. All four hit their seats near 0.85 mm downward offset at initial withdrawal. The adverse stop exceeds 10° even under some rapid cutoff scenarios. | Retain the appearance and independent eye. Resolve radial capture, gear failure, heat and dynamic braking before crediting yaw. |

The studies answer different questions. S56-M and S56-D are alternatives, G58 uses a G57-derived geometry, EE59 places receiver gauges on S55 and changes energy and mass separately, and L37-C uses the S54 family. No single assembly contains all these changes. Preserve ordinary authorized access, privacy controls and operator-approved export. The full mission requires autonomous, consent-bounded room attribution, quality checks and return with inaccessible rooms identified. The present work contains no application software or authorization to operate.

## Evidence

Run `python3 -B report/check.py` here for the offline checks. [Replay and coverage](report/REPLAY.md) distinguishes the portable numerical results from independent reconstructions that need the separately retained native originals. [Source archive fingerprints](sources.csv) and [member decisions](scope.csv) cover included and excluded study files. Supplier links document facts only. No supplier files are included.

