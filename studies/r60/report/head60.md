# A36 • What still restrains the head after a broken output?

**Keep the mass redistribution for study. Reject moving assembly.** The independent STEP import gives a 467.50 g plate, and the ledger gives 6.970 kg with one provisional 280 g rotary link. The 588 translated parts move 33 mm rearward and 5 mm laterally. Across 25 inherited gaze positions the upper first moment peaks at 2.798 kg·mm. This helps balance without a steel counterweight. It neither restrains yaw nor proves clearance of a displaced head.

## An actual interference witness

I rotated A36's S5_cap_175 about world +Z and translated it relative to the stationary R9_fore_cap. At +98° a 2 mm shift toward the shoulder (−Y) gives **1.228 mm³ common volume**. At +96° the nominal gap is 1.582 mm. With −3 mm Y and +1.5 mm Z, overlap reaches 7.424 mm³. Changing the sign of the Z offset to −1.5 mm leaves 1.459 mm gap. These are solid intersections and distances at specific poses, not predictions of actual displacement or a continuous sweep. Preserve the exterior. Recess the offending fastener or constrain motion positively, then check the actual signed bias, pitch, joint runout and impact travel over full rotation, including all adjacent hardware. Never use the shoulder as a stop. The separate low-profile fastener gauge in L36 is excluded from the A36 assembly and the witnesses above.

## Upper joint loss is a distinct fault

Suppose the spindle-to-roof connection loses restraint. The brake below the spindle has no torque path across that break, even if its own mount is completed. The 0.30 mm axial space between the Cobot90 and carrier gauges provides no positive connection by itself. I isolated the roof, surrounding rail with its eight attachments, split pieces and translated head hardware, excluding the six failed mount screws. This gives **2.4075 kg**, distinct from the complete rotating and purchased masses. No motor torque crosses the separation. No friction credit from catch pads. A guide keeping the upper coaxial is an optimistic assumption. If it cannot, the clearance test governs first.

For the 0.5 rpm challenge the replay uses the worst first moment and lowest polar inertia from those poses, adds 250 g at 170 mm, 1 mm equivalent axis error and 1.1152 kg·mm mast error. It credits no added inertia. Sustained adverse acceleration of 4.5 g per horizontal axis gives 3.064 N·m. This is a sensitivity to the assumed acceleration history, not a measured impact. Travel reaches 10° after **63.22 ms** with no restraint. Divide the initial kinetic energy plus fault work through 10° by the angle left after the specified latency. The resulting ideal step brake needs **3.98 N·m at 30 ms, 5.15 at 40 ms or 31.15 at 60 ms**. A hypothetical independent 6 N·m step must act by 44.04 ms with zero ramp and no lost motion. Shorter travel or real torque buildup tighten that condition. The model does not cover an intact shaft with persistent drive.

Require a positive output attachment downstream of the break, reaction independent of the spindle, and independent retention of the roof and rail. The existing 86 mm fastener circle is a load reference only. The 40 ms comparison means 59.8 N tangential at that radius before factors. Separate axial screening at 5.5 g with a 0.7 mm gap and 0.5 mm linear pad stroke gives 688 N on one pad and just 0.3 mm face margin before tilt. No shared roof, rail fastener or deck failure is covered by that calculation. Verify the brake's guaranteed torque-time curve, energy, loss of drive power, creep, bidirectional retention, single support loss and reaction through real joints. Require the smaller of actual safe travel and 10°, with margin for measurement uncertainty, before reconsidering motion. A [catalog holding figure](https://mayr.com.sg/wp-content/uploads/2025/03/p_898000_v06_en_05_10_2023.pdf#page=8) or [mean switching time](https://mayr.com.sg/wp-content/uploads/2025/03/b.8981_Cobot.en_.pdf#page=18) cannot establish that chain.

## What ratings would change the decision?

Use a 10 ms linear buildup from first torque to the indicated minimum. For the intact fault keep the 0.65 N·m drive contribution throughout the stop and bound all three rotating-bearing shares in loads36.csv. For the separated upper case assume zero drive and require a distinct brake on the still-retained side of the break. The comparison below is a design screen, never a catalog capability.

| Hypothetical minimum | Detached travel, 20 ms lag | Intact travel, 20 ms lag | Latest intact onset for 10° | Maximum persistent drive at 20 ms |
|---|---:|---:|---:|---:|
| 4.4 N·m | 5.27° | 13.70° | 16.29 ms | 0.462 N·m |
| 6.0 N·m | 3.25° | 5.19° | 29.83 ms | 1.472 N·m |

The 4.4 N·m case fails the assumed 0.65 N·m demand even if the isolated upper can be caught. The 6 N·m curve merits a supplier comparison only with a guaranteed lower torque envelope and a separate hardware limit that survives drive and feedback faults. A sustained 4.95 N·m motor contribution plus the challenge exceeds either brake, even at zero delay. Measure actual cold breakaway, lead drag and loaded motion torque before accepting the 0.65 N·m operating hypothesis. The limits include no allowance for uncertainty. Apply the stricter condition across all failure modes.

## Tool sequence

Distinguish driver approach by head orientation. All 14 top-entry M4 shanks start below Z980.699, so minimum bolt height alone misclassifies them as lower-entry hardware. Isolating the plate on A36 with the shifted group deferred except the CP floor screws and bare legs clears 14 of 14 straight Ø3.70 × 120 mm top bit paths. This is a local check. Lower LCD screws crossing the rail during later insertion, obstructing covers, full tools, support and independent capture still need a common assembly sequence.

## Reproduction

Run `python3 -B head60.py ../L36 | cmp - head60.txt` from this report directory. Seven L36 tables supply the ledger and transformation. Standard-library mode uses recorded plate properties and prints captured collision witnesses. To remeasure, supply the original L36 directory as second argument with CadQuery 2.7 available. This checks the SHA-256 pins for plate36.step, joint36.step and A36.zip, reimports both exchanges and verifies all five BREP witnesses and the staged tool gauges. No source solids are distributed in this report. No fabrication, operation, physical test or procurement approval.
