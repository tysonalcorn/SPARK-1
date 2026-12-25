# T8 · Lock alignment and screw retention

**Keep the badge closed. No home service.** This is a workshop review of the unchanged [L8 keeper geometry](../../l8/service/T8.zip). A controlled loose replica still requires a rated independent holder, torque reaction and secondary containment. Neither the holder nor its ratings are established. No service, assembly, lifting, fabrication or powered trial is authorized.

## Travel versus lock alignment

The [L8 axial screen](../../l8/service/service.md) allowed 3.75 to 4.50 mm of rise. This checked screw travel. The lock has an additional geometric condition. Use the cheek frame with outward U at +46° from X, perpendicular V and W equal to Z less 1040.7 mm. The three fixed guide bores center on U196.10. The two tab bores start at U191.85. Their axes align after a 15° turn and 4.25 mm rise.

For the straight Ø3 gauge, the fixed holes allow 1.68 minus 1.50 = 0.18 mm radial shift. The tabs allow 1.70 minus 1.50 = 0.20 mm. At exactly 15°, the **centered tangencies are 4.05 and 4.45 mm**. Allowing the gauge to float within the fixed holes pushes ideal tangencies to 3.87 and 4.63 mm. Both limits have zero margin. These are pin-only bounds. The latter upper bound also exceeds the original axial screen.

| Case | Result with the rigid exported geometry |
|---|---|
| Rise 3.75, centered | Tab mismatch 0.50 mm. Common volume 7.41792 mm³. |
| Rise 3.75, pin shifted 0.18 toward the tabs | **0.12 mm remains** after exhausting both clearances. Common volume 2.32235 mm³. A centered Ø2.30 probe passes. |
| Rise 4.50, centered | Excess 0.05 mm. Common volume 0.70048 mm³. A deliberate 0.115 mm pin float can fit the bores there, without proving loaded retention. |
| Rise 4.25, turn 14° or 16° | Both turns interfere with the centered gauge. |
| Rise 4.25, turn 15° | Nominal bore alignment. Actual bolt fit and load remain open. |

[Alignment cases](alignment.csv) compare the shank against the lid and tabs only. Six of 15 obstruct the modeled shank. Tangency, an undersize probe and a floating pass are excluded from acceptable witnesses.

## Candidate measurement window

Require **4.19 to 4.31 mm rise and 14.8° to 15.2° turn** for the controlled alignment study, measured under load including instrument uncertainty. This proposed subset of geometric clearance still requires manufacturing proof. The tab extents stay inside radius 19.25. A conservative lower bound on tab clearance to a fixed-axis shank at angle error A and axial offset D is

```text
0.20 - hypot(D, 19.25 × sin(A))
```

Axial and angular offsets project onto orthogonal directions normal to the tab bore, and the projected shank radius cannot exceed 1.50. At D = 0.060 mm and A = 0.20° this leaves 0.10992 mm before further error. Allow **at most 0.080 mm combined radial error** per bore, including diameter variation, registration, shank tilt, form, wear, unmeasured flex and remaining uncertainty. This leaves 0.02992 mm at the tabs and 0.100 mm at the fixed guides. The narrow remaining margin and lack of a positive centering fixture are release blockers. An unconstrained 0.18 mm shift in the fixed holes alone could exhaust the budget.

**Actual bolt caveat.** The [specified M3 × 55](https://accu-components.com/us/metric-cap-head-screws/10638-SSC-M3-55-A2) lists 18 to 19 mm of thread. At nominal length the tip reaches W+30.5 from W−24.5. Its thread transition is near W+11.5 to +12.5, before the positive tab at W+13.997 to +19.25 and far guide at W+20.4 to +24.5. Both encounter threads. Verify actual length, runout, contact, backlash, wear, thread-root bending and nut retention. The cylindrical gauge screens passage only. A seated nut cannot establish full cylindrical bearing in all five bores.

## Loaded screw travel

[Stack results](stack.csv) enumerate 1,024 endpoint combinations per axial screen using the L8 assumptions. The proposed rise interval leaves a minimum **2.29 mm tip setback**, **1.25 mm guided shank** and **0.69 mm free axial range**. These values assume the positive angular restraint holds. The original 0.55 mm minimum full thread at capture is just 1.375 pitches. Sectioned thread evidence, one-pickup failure and actual pullout strength remain required.

The archived 5.60 mm screw lift has 0.10 mm nominal head clearance. Moving each screw inward 0.20 mm intersects the gate by at least 0.40267 mm³. In the proposed interval the loaded lower stop can reach 5.66 mm. A head held rigidly at 5.60 could therefore interfere by 0.06 mm. If a future instrumented replica independently controls every screw, 5.85 to 6.00 mm is a diagnostic lift band with 0.19 mm minimum clearance below and 0.35 above. The present tool cannot enforce that band. During free travel the head may rest on the gate. Prove contact load and continued guidance independently.

## Required sequencing interlock

A separate holder would have to enforce each transition. Four static samples at 15°, 10°, 5° and 0° with the bolt and nut absent found no obstruction in 52 candidate pairs. There is no demonstrated passive hold against reversal. These samples do not prove a continuous safe path.

1. **Support before capture.** Require a fixed inert replica, enclosed catch, separately verified pickups and positive reaction to tool torque. Preserve the blind wall. Any lost support blocks further travel.
2. **Capture before release.** Require actual full thread engagement of at least one 0.4 mm pitch on all four screws at handoff. Verify the gate under each head before final disengagement. Maintain angular restraint even while unpinned.
3. **Lock before transfer.** With the cover still seated, require the loaded window above, a retained bolt through every guide, verified nut engagement and four independent tip and guide witnesses. Reject setback below 1.50 mm or guidance below 1.00 mm after uncertainty. Require retained lift, centering and rotation constraints throughout return, including any reversal.
4. **Reseat before unlocking.** Independent support and full seating precede any lock release. Keep the gate angularly captured until all four positive thread starts have been independently proven. Verify retention before releasing the pickups. Stop and contain on a missing witness, misalignment, obstruction, dropped part or failed lock.

## Replay

Run `python3 -Bu check.py` here with Python 3.12, CadQuery 2.7.0 and cadquery-ocp 7.8.1.1.post1. It reads the pinned T8 archive and compares the two local tables. In a scratch copy only, add `--write` to regenerate them. No operating code, mechanism change or machine output is included.
