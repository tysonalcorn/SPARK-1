# Three floors require a service strategy

**No crossing, live exchange, charging or unattended work is qualified.** Keep the two separately protected, low battery bays as a study. A 3 h mixed-duty screen and a 24-room survey answer different questions. One upper source cannot make up a traction shortfall or vice versa.

## Calendar and energy

EE57 compares a 48 V 30 Ah pack on each rail. Using its assumed cold discharge curve, 75% capacity scale, 2.2 V offset, 86.25 mΩ per source, 15.6 Ah per rail, 40.5 V minimum planning guard and a 20 A current screen, I replayed the four locations of a single 30 min hold. The five-second maximum integration step uses the higher voltage root of the constant-power quadratic. Neither measured ESR nor a charge-temperature allowance is implied.

| Conditional case | Upper / drive | Meaning |
|---|---|---|
| Thermal model, high L34 draw, 3 h mixed | 13.23 / 13.53 Ah | Arithmetic headroom only |
| Same with adverse drive heat sink | 13.23 / 15.73 Ah | Peak guard lost at 171.58 min |
| Thermal model, 4 h | 18.11 / 18.64 Ah | Both exceed 15.60 |
| Uninterrupted 469.38 min example | First reserve at 134.37 min | Cannot finish, including the final authorized export |
| Staffed ground room within 2 min each way | Worst leg 14.30 / 14.03 Ah | Conditional 41.18 V minimum. Added loads during travel and pulses can consume the margin at about 18.6 / 18.4 W |
| Ground room 8 min each way | Worst leg 15.14 / 15.49 Ah | Capacity alone looks adequate. One delay position yields 40.425 V and fails the guard |

Mixed and uninterrupted figures are the frozen EE57 control rows. The independent replay recomputes every nearby field, rail, hold position and calendar plus the longer ground return. Even a two-minute approach is at most 7.2 m at 60 mm/s before turns and access delays. The illustrative 242 W arm demand with the L34 yaw load gives **40.184 V** at the separate weak-source test point, below 40.5 V. Reserve the peak or inhibit the combination independently. The energy schedule cannot cure an infeasible instantaneous load.

Fields visit 7, 7, 6 and 4 rooms once each, then export once with approval. A roaming crew schedule uses three elevator trips and 528.38 active minutes. Returning to ground between fields needs seven elevator trips and 583.05 active minutes. Extra stops increase dependence on verified landings. The time study assumes successful passages and does not predict them.

* Two pairs, one carried at a time, can support an **attended** staged investigation if exchange becomes qualified. Ground-room single-visit time spans 783–834 min with concurrent supervised charging, 30 min exchanges and two independent offboard channels. A two-visit plan leaves 481–503 min of supervised turnaround between visits. No operator labor, transport or venue permissions are included.
* Three pairs with staffed recharge or four precharged pairs yield the same faster 673 min schedule. Each extra pair is 12 kg bare and **$1,299.98** at the comparison tier, before carriers, spare protection, equipment, tax or delivery. Do not add spare mass to the vehicle. These comparisons do not achieve autonomous continuity.
* For one onboard pair in the same four ground-return legs, fresh-start currents lower-bound discharge at equal load in this monotonic model. The faster of two ideal simultaneous 5 A channels cannot bypass the slower rail. At least max(sum of fresh U Ah, sum of fresh D Ah) − 15.6 Ah must be restored on the limiting rail. With no charging during modeled work, zero charge overhead and no losses this adds at least 398.3–399.0 min, yielding 981–982 min before taper, alignment, supervision or additional recovery. EE57's idealized full-refill schedule gives 1,006–1,027 min. These bounds depend on that route and chemistry and confer no autonomous charging capability.

The [BOOANT product](https://booant.com/products/48v-30ah-ebike-battery-pvc) and [data sheet](https://booant.com/cdn/shop/files/BOOANT_48V_30Ah_PVC_eBike_Battery_Datasheet.pdf?v=4232240813619971812) describe a 54.6 V 5 A charger, roughly seven hours for a full charge and a 0–45 °C charging range. The [supplier terms](https://booant.com/pages/terms-of-service) require an approved charger and supervision. A contact rating or a simulated calendar cannot authorize unattended docking. Full autonomy depends on an independently qualified charging architecture with explicit battery-maker compatibility, or adequate usable energy for the entire route and safe return.

## Can the packs actually come out?

The independent STEP witness identifies 76 installed, 76 withdrawn and 14 receiver solids by volume and bounds. The D carrier moves 205 mm and U moves 265 mm in opposite directions. One gauge at a time expands the S54 lateral envelope to about 840 mm for D or 896 mm for U. Both overlays together span 1,106 mm before hands, fixtures, casters or safe standing space. Reserve an off-route room. The two receivers are not installed vehicle mass.

Each of the two checked chassis files has 96 clear nominal increments and 11 binds in 16 tilted samples. The parked U cover conflicts. Rigid tray-edge tilt alone consumes a 1 mm backup gap near **0.216° U and 0.279° D**. Just 0.01° beyond those values produced 7.59 and 3.55 mm³ of geometric overlap in the isolated witness. The pack center reaches the outer bank only after roughly 92 mm U or 62 mm D. Projected support length cannot establish transfer reactions.

Require positive, independently founded receiver retention and separate anti-runback over the full stroke before releasing either stop. Verify lock state, misalignment, end stops and support-loss containment with inert replicas in a separately approved review. Resolve cable slack, terminal shielding, connector order, physical motion lockout, isolation, restart inhibition, welded contact, stored energy and safe discharge verification. No removals under power. The study includes no qualified cart, anchor, live battery or home handling sequence.

## Local route evidence

Run `python3 routes.py > route-local.csv` outside the repository using the script path. The two alternative itineraries total 182 rows. All start unavailable. Keep site information private and local. Subdivide into one row per actual door, landing, approach or obstacle, including the return path. Record operator-defined scope and permission, local asset and floor ID, date, load, uncertainty and reference. Measure clear opening at the achieved angle, hinge side and swing, threshold shape, turn and escape space, handle reach, latch force and closure. At each landing record the signed destination height relative to departure, gap, grade, heading, yaw, relevel behavior under changing load, time allowance, button reach, people and obstruction risks. Log both directions separately. Never infer clearance or operability from nominal accessibility.

Use ordinary authorized controls only. No access bypass, special or emergency functions, holding doors open or obstructing egress. Unknown geometry, a person in the risk zone, an inaccessible return, unexpected resistance or unavailable energy requires a safe stop or retreat before commitment. Mark missing rooms, rejected or incomplete scans, quality and reason explicitly. Keep coverage and floor attribution independent of transport status. Operator authorization and an independent stop remain required, with export only on explicit approval. No application software or collection is part of this review.
