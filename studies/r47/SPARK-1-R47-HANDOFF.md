# SPARK-1 • R47 independent decision
Socially Perceptive All-Purpose Robot Kit · Research only

**Keep the 48-inch silhouette and useful arm as requirements. Do not select a base or release even the inert fixture.** A lighter direct neck helps, but the tested upper stack still sits too high. The first decision is whether a protected low bay and lighter high-mounted equipment can meet the combined moment requirement in working poses. The 50 kg catalog payload alone cannot answer it.

## What changed the decision

* **Exact base evidence.** The [SLAMTEC H5M11-R148V manual, rev 1.8, p.21](https://device.report/m/c09aed6dcfd7dfdb8ba5e66eea1d54e6363bbe8988fc41a5889783ac87463909.pdf#page=21) shows a bare center at Z103 mm and recommends a complete center at or below Z300. At 60 kg that permits 11.82 kg·m of net vertical first moment from the added hardware about Z300. It is a geometric screen. No allowable attachment moment was established. Normal shutdown permits pushing. Powered emergency stop blocks pushing. Abrupt loss, a failed side, stopping distance, independent holding and safe restart remain open. The manual lists 365 mm chassis height and the current [product table](https://www.slamtec.com/en/48v-hermes/spec) lists 357. Resolve exact revision and controller before using either as a mounting datum.
* **Mass.** The L21 receiver and head total 7.233 kg including six common screws and a lead allowance. The earlier 8.505 kg ledger drops by 1.273 kg. The 9.928 kg S43 stepped assembly has a different boundary and is a mutually exclusive option. I replaced endpoint assumptions with actual volume centers for 180 modeled uniform parts. This narrows the conditional intervals, including the lower endpoint for B60, which now also misses Z300. These are model results with assumed densities, a partial hand, a proxy adapter, 10 kg of open hardware centered at Z450, a 500 g object at shoulder height and a flat pack centered at Z460. Actual measurements could change either bound.

| Pack | Gross kg | Submitted upper Z, mm | Refined Z interval, mm | Payload reserve before extra yaw |
|---|---:|---:|---:|---:|
| N40 | 100.29 | 308.86 | 300.99–304.89 | −482.19 Wh |
| N50 | 102.99 | 312.82 | 305.16–308.96 | −194.19 Wh |
| B60 | 101.69 | 310.94 | 303.18–307.03 | +93.81 Wh |
| N60 | 105.79 | 316.72 | 309.26–312.96 | +93.81 Wh |

* **Working poses govern.** In the B60 sensitivity, moving a 250 g palm allowance out of the open budget at Z450 and into actual posed geometry brings the example upper bound to Z313.0 with 500 g extended, and Z315.0 for the high button without payload. The button example needs a further 1.52 kg·m reduction, equivalent to 2.38 kg removed at Z940 with the remaining assumptions fixed. Lowering only the battery cannot do it above this base. Preserve crown, eye, tray, folded arm and sensor fields. A new load path with energy storage integrated low in the chassis deserves priority over another deck-mounted pack. Exact OEM mounting, stop and tip limits are prerequisites for a selection.
* **Power.** Over 469.38 min, Hermes propulsion margins are +385.30 Wh or +147.27 Wh under different assumptions. The independent 2,880 Wh payload source has +93.81 Wh only on the optimistic supply path before incremental yaw. Active yaw throughout 5.155 h takes that to **−9.60 Wh cold or −46.97 Wh hot**. Scan-only yaw over 1.3 h retains +67.95 or +58.61 Wh and is worth evaluating for coverage. Fully regulated payload power misses by 184.19 Wh before yaw. Three supervised cold starts can cover the upper-only energy cases. Two 20-minute standby periods can still exhaust the base. No live exchange or qualified charge path.
* **Arm.** All 801 static cases reproduced. With the same 250 g hand allowance the elbow exceeds the 9.6 N·m rated-at-speed reference on **37/37** partial pull poses, reaching 11.62 N·m or 13.68 with an adverse 5 N vertical load. A 5 N button and separate supported 500 g extension remain useful static studies only. Resolve hand mass, lateral following, dwell torque, arrest, grip and the actual mount load before any contact proposal.

## First build and service

The 1,962-body direct model clears 48 early tool checks. Fourteen of 16 late paths fail. The tabletop trial at 0.35 mm shift and 0.10° rotation clears nominal screws but collides at two maximum-size heads. Both S43 and G43 fixtures let a nut slide out of the slot without its mating screw. A missing first keeper permits 2.234 mm tip motion. G43 has 48 binding combinations in 576. Require positively closed rail ends, independent containment before inserting any loose part, a proven foundation and a measured tolerance stack.

Both base heights intersect 248 retained bodies. The protected low B60 intersects 66 seated parts and 72 on a straight forward draw. The tall plug gauge cuts the rotary driver by 3,491 mm³. A 42 mm lateral dock offset clears this isolated plug gauge with 9.7 mm to the driver, while the tall pack itself still hits 55 parts. No supported service route is established.

**Appearance requires real geometry work.** The S43 black caster drums show travel and the all-gray D14 accent is a palette issue. The tall guard, exposed cable and link, and plain tray are physically modeled. EXTERIOR.md compares all three source views. An isolated editable lower-face relief on the early S44 split cowl adds 5.53 g across two halves and preserves the 1 mm seam. This suggestion needs the full revised assembly and an exact printer trial. Neither S44 nor L22 is a frozen R47 input.

See the accompanying R47 evidence archive for exact inputs, source reconciliation, replay scripts and excluded conditions. All checks were digital. No supplier contact, purchases, publishing, fabrication, lifting, charging, power, motion or operational approval.
