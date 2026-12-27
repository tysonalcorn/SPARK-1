<!-- SPDX-License-Identifier: MIT -->
# SPARK-1 · R69 engineering review

**Keep the current 629.7 mm width. Hold fabrication, purchasing, charging, host connection and all powered operation.** This review covers five separate digital studies. The [project home](https://github.com/tysonalcorn/SPARK-1/tree/6d83ea82ada04e3d146f45af379f30d4d3e19ed1) retains the parked S30 design and its parts register. S64 uses the later S63-P/L42 parked geometry to study the door problem. Neither assembly is a working robot.

| Decision | Evidence and next change |
|---|---|
| [Keep the stowed shape and rework the grasp](report/door69.md) | All 160 manual opening paths intersect. In the 812.8 mm example the centered grip reaches a palm conflict by 68.25° on push and 50° on pull. Test a change of orientation or a controlled handoff through opening, passage, release and re-latching. |
| [Separate powered motion from arrest](report/contact69.md) | G67’s downstream brake preserves one load path on gearbox release. G68 gives 21/24 heavy uniform powered cases at 24 N·m on a 31.75 × 6.35 mm edge, but zero intact holds at 5.5 N·m. Require a positively retained wheel and verified independent stop before route credit. |
| [Retire the inherited wiring](report/fit69.md) | A missed overlap is inside both solids. The adjusted EE69 exit clears nominally with the [support fixture](report/service69.md). Lift errors and shared support loss still matter. |
| [Reject direct battery feed and keep energy separate](report/packs69.md) | A charged pack exceeds the compared actuator input by 2.6 V. Regulated three-hour operation depends on losses and simultaneous loads. Four hours and the full 24-room survey remain unproved. |
| [Preserve continuous head rotation as a goal](report/neck69.md) | L46 fits nominally. The fault-stop window, electrical margin and roof support fail adverse cases. Keep the independent expressive eye, camera and mast. |
| [Cost and mass](report/ledger69.md) | Scopes include different wheels, heads and power hardware. The comparison tables count each replacement once. Significant hardware and qualification remain unpriced. |

## Read the evidence

[View the four rejected STEP examples and construction inputs](GEOMETRY.md).

* [Assembly and print records](report/service69.md) link directly to the exact prior inventory. [Hand interference](report/gauges69.md) and [head geometry](report/geometry69.md) describe the independent CAD readbacks. The geometry selection is optional. The text review stands on its own.
* [Replay](report/REPLAY.md) uses portable checks and distinguishes them from native CAD inspections. [Source hashes](sources.csv) and the [member inventory](scope.csv) identify exactly what is included and excluded. The [R68 comparison](https://github.com/tysonalcorn/SPARK-1/tree/7352786667fd31b43c58b31fde31036fae55d931/studies/r68) remains separate.
* The intended mission remains authorized multi-floor surveys, ordinary unlocked doors, normal elevators, useful manipulation and consent-controlled computer assistance. Keep unverified routes unavailable, report coverage gaps, preserve egress and default all data sharing to off. A staffed energy schedule or separate door operator cannot establish autonomous performance.

All results are calculations, digital geometry or source comparisons. No supplier approval, physical trial or deployment clearance is implied.
