# SPARK-1 · R65 independent engineering review

**Digital research only. No selection or approval to purchase, print, fabricate, assemble, power, charge, handle or operate.** The parked main reference and bill of materials remain unchanged. [Prior R64 review](https://github.com/tysonalcorn/SPARK-1/tree/d208f93f43d5a5d279284afc338c0c30caee622f/studies/r64).

## Decision

Keep the four S60-U road stations as a **packaging reference** inside the 629.7 × 630 × 1,219.2 mm exterior. Retain the sculpted pods, tray, long arm, expressive eye and camera, continuous yaw goal and authorized computer and survey functions. Neither the lower mass nor the integrated drive proxy solves the loss of a corner. Block both the G62 tread roller and the S60-B gapped auxiliary for operation.

| Alternative | Loaded study mass | First corner, partial | Four plus common and path-specific power references, partial |
|---|---:|---:|---:|
| S60-U, integrated proxy, without backup | 116.51 kg | $641–812 | $5,567–6,251 |
| S60-B, U plus independent reserve wheels | 131.85 kg | $1,307–2,111 + €87.99 | $7,620–10,836 + €351.96 |
| G62 K plus tread roller | 122.34 kg | $1,093–1,534 + £264.16 | $7,172–8,936 + £1,056.64 |
| G62 HG plus tread roller | 127.90 kg | $1,313–2,253 + £264.16 + €143.99 | $8,185–11,947 + £1,056.64 + €575.96 |

S60 masses are before the later electrical allocation and L42. G62 masses include L41. The S60 price comparison borrows the EE64 K electrical **price perimeter only**. No electrical fit or mass transfer is implied. S60-B lacks a price for all four independent brakes. The G62 brake prices do not buy a functional stopping system. See [complete scope and allowance ranges](report/cost.md), including open work beyond those partial figures.

## What changes the decision

1. **Retain the load and a braked road contact after a fault.** With four gapped auxiliaries S60-B satisfies the rigid support equations in all 324 sizing cases. The best three-station subset misses five. At 0.10 g with grip 0.60 left and 0.25 right, even an ideal controlled backup needs at least 5.46 N·m with 12 N·m available on surviving mains. A fixed spring cannot be assumed to modulate. [Stop and sill challenge](report/stop.md) · [component evidence](report/vendor65.md).
2. **Change the service jig before integrating the power tray.** EE64's middle support occupies 78,400 mm³ of S60-B's crossbars. A pair of separate support frames under the pan is worth a controlled CAD iteration. The surviving support projection improves on B, but the same layout on U loses margin with small errors. This does not justify adopting B. [Transfer and assembly](report/transfer.md).
3. **Protect the weakest supply.** Independent 737.34 Wh dispatch budgets cannot be pooled. Three-hour K target traction needs 858.41 Wh. The cold path loses its voltage margin at restart. [Power and survey](report/power.md).
4. **Retain the upper load independently.** L42 changes one plate loss into a more favorable calculation while its bars remain seated. A failed shared seat remains consequential. [Head, access, stress and yaw](report/yaw65.md).

The economical next comparison is a retained hub and fail-safe downstream brake with documented output-side ratings and replaceable bearing seats, carried on the original hub centerline. Require a separate reaction to the chassis that survives the same lost support. The retained path must still provide support and brake reaction after the common drive or shaft fails. Screen the complete load path, stroke, actual tire geometry, installed and failed contact loads, service removal and 24 V heat together before costing a second unit. No such catalog combination is established here.

[Replay instructions](report/REPLAY.md) · [frozen studies](sources.csv) · [inclusion and exclusion ledger](scope.csv). Original project analysis under the repository MIT license. Source specifications and prices are references only.
