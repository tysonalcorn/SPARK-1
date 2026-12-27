# SPARK-1 · R68 independent engineering review

**Keep the 629.7 mm shell. Keep the robot parked.** S63-P with supported L42 is the best reference for planning assembly. Its removable wheel mount still binds under combined offset and roll. No reviewed module establishes independent braking, support after wheel loss or sustained survey endurance. No purchase, fabrication, lifting, charging, powered test, motion or deployment is authorized.

This research preserves the 630 mm length, 1,219.2 mm overall height including mast, sculpted wheel pods, one long folding arm, tray and independent expressive eye. Continuous head motion, object handling, normal authorized door and elevator use, consent-controlled computer assistance and autonomous multi-floor capture with operator-approved export remain requirements. No operational software or autonomy is supplied.

## What changed the decision

1. **The final S63-P battery bay differs from EE68's input.** Rear drive faces moved from ±73.7 to ±86.2 mm. The [eight prior conflicts](report/bay68.md) belong to the early host. I transferred all 86 STEP bodies to the final 2,351-solid host, replacing the four existing pan parts once. The [seated and four withdrawal poses](report/bay68native.txt) have zero positive host overlaps. The reported 3.651 mm clearance applies to cables and plugs. At the housing, a wider stress envelope overruns the plane by 0.566 mm. An independent [exact solid stress check](report/fit68.md) confirms interference with additional housing error. Support and restraint remain unresolved.
2. **Separate wheel removal tests missed a combined failure.** Outward travel of 2.20 mm alone clears. At nominal 1.45 mm, −0.5° roll also clears. With both 2.20 mm and −0.5°, [all four tires touch their shields](report/shield68native.txt) at the initial pose and the right-front conflicts at 9 of 14 heights. The first 0.001 mm³ crossing is near 0.465° magnitude at 2.20 mm. Treat this as a bound on the rigid gauge. A guided support fixture needs independent capture, coupled roll/travel control and allowance for actual tread and cable movement.
3. **Stopping and remaining upright require different hardware.** The free-running 2 N·m pulse model eventually settles but cannot meet the straight 0.05 g request. On a 2% grade, the sizing-CG support calculation with the right front detached fails all 36 grade-only checks. One keeper tie can take 22.30 kN against 19.50 kN assumed proof before preload. Establish an independent output-side reaction and a separate frame catch before treating the drive as a candidate. See [station](report/station68.md) and [keeper](report/stop68.md).
4. **Do not select L45.** Its 725 g replacement increase applies once over L44. Six catch stations improve redundancy, while the roof and common capacity remain open. At low inertia a modeled jam reaches 11.494° against a 10° budget. The 105 ms winter case has insufficient refill power at ten-second intervals. [Independent yaw check](report/neck68.md).
5. **Opening a door and crossing the doorway are separate path segments.** Eight of twelve constrained grips encounter obstructions. The other four end far from a through-heading. [Door and service comparison](report/fit68.md) reproduces 1,092 handle coordinates and checks the parked straight sweep continuously. Prioritize a connected supervised mock path including release, arm stow, safe retreat and unobstructed closure. Elevator edges, loss of grip and emergency stop remain independent tests. Never infer site access from a geometric comparison.

## Alternatives and cost boundaries

Planning masses include the stated provisional loads. Compare a single row at a time. USD figures exclude unpriced items and leave foreign currencies separate. The first two rows include study-specific historical joint costs. The S63-P rows already include the USD 130 correction to match the larger joint envelopes.

| Configuration | Planning kg | Partial USD | Add separately | Qualification |
|---|---:|---:|---|---|
| EE67 CR with L44 high | 141.000 | 16,715.58–25,257.58 | JPY 79,920 | Marginal three-hour energy, cold pickup fails |
| G66 B with L44 high | 129.745 | 13,555.25–20,345.25 | CNY 9,116 | Nominal service comparator only |
| S63-P supported L42 | 128.286 | 12,984.56–15,614.56 | CNY 9,116 and EUR 3.70 | Parked article, 55 unresolved rows |
| S63-P with L44 high | 129.978 | 13,907.07–20,877.07 | CNY 9,116 | Matched USD 90/h shop scenario |
| S63-P with L45 high | 130.703 | 14,402.98–21,732.98 | CNY 9,116 | Same rate, proposed head rejected |

**Scope correction.** EE68's earlier P estimate omitted the USD 859 shoulder and used a USD 729 elbow instead of USD 799. Final S63-P is USD 929 higher at both endpoints. EE68's separate G66 B and L44 basket contains USD 7,556.31 in purchase references plus CNY 9,116, USD 71.98 stock minimum, USD 841.96–1,916.96 materials/printing/consumables and USD 5,085–10,800 shop work. The 85 unresolved or shared entries have no automatic price. The 54–98 owner hours are additional time. [Scope and source notes](report/basis68.md) · [purchase replay](report/book68.txt) · [replacement audit](report/subtotal68.txt).

**Practical build path.** Separate precision machining and restraint verification from [home assembly](report/home68.md). A first S63-P corner screens at USD 632.57–1,056.57 plus CNY 2,279. Four share stock and setup at USD 1,307.15–2,587.15 plus CNY 9,116. These figures exclude independent arrest and qualification. All 2,351 occurrences are mapped, but 2,058 route to a broad unresolved cross-reference. The mapping cannot issue an order list. The 26 current Creator 5 Pro [offline plate records](report/print68.txt) total 1,991.86 g and about 144 h 17 min. Four 1 kg spools cost USD 91.96 at the assumed rate. Ivory has about 15 g left after 15% extra. An optional extra spool would be USD 22.99. No print, seam, toolhead or structural qualification follows.

## Separate the daily target from the survey

G66 B saves 8.658 kg at four cartridges against G64. It saves only 0.982 kg against EE67's integrated alternative and about 1.77 Wh in three hours. Its 630.40/742.35 Wh upper/drive demand runs against 666.84 Wh on each supply. The traction gap is **75.52 Wh**. A 5% demand increase needs 37.54 W of net reduction. The 705.024 Wh alternative still misses by 37.33 Wh before fit and protection. Four hours requires 836.81/989.80 Wh. The CR scenario's 5.08 Wh mild margin disappears with 5% growth. [Power](report/energy68.md) · [cartridge ledger](report/module68.txt).

The 469-minute, 24-room G66 B example needs 1,947.63/1,979.67 Wh and reaches first modeled mild reserve at 124.83 minutes. Three full dispatches leave only 20.83 Wh traction before returns, startup, switching and interruptions. This cannot establish an autonomous recharge or return plan. The corresponding S63-P/L45 sensor case needs 1,960.05/1,984.68 Wh. Preserve the authorized multi-floor goal, explicit missed-room reporting, person avoidance and safe recovery. Credit neither automatic charging nor a live pack exchange. [Dispatch replay](report/dispatch68.txt) · [head and vehicle reconciliation](report/cross68.txt).

## Evidence

[Reproduction instructions](report/REPLAY.md) · [pin list](sources.csv) · [input scope](scope.csv) · [prior independent R67](https://github.com/tysonalcorn/SPARK-1/tree/54c7bd9939e153a94b46623266ef4b462b606403/studies/r67). Original text research under the repository license. The parked baseline, canonical BOM and earlier studies remain unchanged.
