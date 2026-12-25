# Access and decisions before another frame

[Decision](README.md) · [Loads](loads.md) · [Metal and fastener sources](sources.md) · [Current assembly reference](../../docs/assembly.md)

## CAD inspection order

This is an inspection sequence for the digital model. Every physical stage remains blocked.

1. **Orient the baseline.** Keep the parked S30 origin. Inspect the upper post faces at Z208, rail attachments and transverse supports before hiding the [59 superseded bodies](results/changes.csv). Preserve the shell and electronics reservations as separate visible groups.
2. **Inspect the alternate off the vehicle.** Load [Direct.zip](results/Direct.zip) once. Two 6.35 mm inner plates at |Y|135 link to 7.9375 mm outer plates ending at |Y|206. On each side the four M12 axes at (X,Z) are (−94,158), (94,158), (−59,124) and (43,124). Each 62.7125 mm sleeve sits in a pair of 3 mm pockets across a 56.7125 mm gap. Separation loads run through the bolts and high nuts. The pocket walls take lateral bearing. The plate floors are 3.35 and 4.9375 mm. Nominal radial clearance is 0.125 mm in each pocket and 0.477 mm between shank and spacer. Unequal first contact, edge breakout and reversal remain open.
3. **Review the four posts and cross-body closure.** The 657 mm profile gauges retain the hole and tray datums. Inspect both shoulder tiers beside the short clamp screws. The original lower crossmember is absent. Existing transverse joints would have to resist racking and torsion. No validated stiffness or end-stop support is assumed.
4. **Check motor fit before considering installation.** With both tire envelopes visible, the four lower M12 heads have zero nominal clearance at |Y|220.5. The motor pilot has 0.10 mm nominal radial clearance. Check the separate motor screw seating issue in [sources](sources.md). The gauges omit the real socket handle, cable bend, threaded engagement and wheel deflection.
5. **Expose the pack and shell reservations.** All 40 straight tool probes avoid the 84 alternate pieces alone. Once the retained bodies return, 16 main, 10 caster and 8 wheel paths encounter obstacles. The six clear axes are caster sockets. D24 accounts for 16 of these paths. Its envelope is a service reservation. With that reservation omitted, 18 paths still hit physical geometry. Detached assembly cannot resolve tire contact or guaranteed future removal. See [40 probes](results/access.csv) and [pair details](results/tools.csv).
6. **Restore both rear skins.** Each T8_L0_rear panel intersects the inner plate, two sleeves and two screws. [711 close pairs](results/fit.csv) cover new-to-new and new-to-retained bodies within 1 mm by bounding boxes. Exact positive common volume over 0.001 mm³ flags a conflict. The pairwise total is 1,705.54 mm³ per side. Tangencies are separately reported for critical tires. Unchanged pairs were not requalified.
7. **Check the print implications.** [62 unchanged mesh members](results/print-review.csv) were hash-checked against the [Creator 5 Pro index](../../print/index.csv). Two conflict with the new solids and ten have tool-path obstructions. All remain on hold. No metal replacement is printable and no new plate, slicing result or printer command is issued.

## Is there a smaller intervention?

A separate [space study](corridors.py) restores S30 and hides only the 12 G30 carrier entries. It does not use the direct-plate overlay. Its [78 probes](results/corridors.csv) identify a possible bridge corridor, with no claim of a functioning part.

| Pair of regions, mirrored on Y | X mm | Absolute Y mm | Z mm |
|---|---|---|---|
| Upper | −81 to 81 | 135 to 143 | 144 to 225 |
| Lower | −60 to 54 | 135 to 143 | 110 to 144 |
| Bridge | −60 to 53 | 143 to 206 | 110 to 139 |
| Rear strip | −59 to −52 | 143 to 206 | 32 to 110 |
| Front strip | 37 to 53 | 143 to 206 | 32 to 110 |

All ten boxes show zero penetration in the retained gauges. Eight short Ø12 axes from |Y|98 to 190 clear these boxes and the retained model. All 32 straight outside probes collide. Twelve local offset tool volumes clear, with no demonstrated insertion path or engaged handle. An underside pair at X52 and X66 leaves a 2 mm overlap for Ø16 washers. The mirrored X−82 position hits the lower rail tie on both sides. Touching planes offer no manufacturing margin. This space test gives no strength, wheel support or fastener credit.

## Evidence needed to reopen the design

| Decision owner | Specific question or measurement | Condition to advance |
|---|---|---|
| Independent structural review | Which events apply to the parked frame, mobile chassis and external restraint? Trace the 3 g reaction through the fixture with a missing support and separate local loss. | A free-body diagram and measured or specified loads close all force and moment balances without a pulling tire, skin load or assumed joint friction. |
| Frame and carrier | Can the housing carry direct shear and reverse loading through documented bearing lands? Obtain effective thread depth, actual motor flange tolerance, local extrusion section, material certificates and joint stiffness. | A positive path bypasses the thin slotted wall. Recalculate asymmetric first contact, fatigue, bearing, edge distance, separation, thermal movement and torsion at worst tolerances. |
| Mechanical and service | Can the wheel, end block, fastener and actual socket enter and exit despite tire runout, panel fasteners and the occupied pack bay? | Signed clearance remains positive over the full tolerance and deformation stack. Demonstrate independent support before removing a loaded fastener. |
| Electrical and battery | Establish pack retention, lead withdrawal, branch isolation, connector envelopes and startup protection on a separate inert plan. | Keep battery gate and host ports closed to use. No substitute electrical layout or battery transfer fixture is installed here. |
| Head, arm and tray | Reconcile the neck, cartridge, tray, cable guide, grip stops and independent arrest with measured load cases. | No unsupported lift, arm fall, head motion or substitution of a later study into S30. The original door, button and authorized computer-assist requirements remain separate validation tasks. |

**Freeze both structural options.** A useful next engineering decision is whether an independently supported stationary fixture can take the severe restraint loads directly at a qualified hard point. If its reaction still transfers through the mobile frame, preserve the full adverse case. A new bridge needs actual supplier geometry and a proven bearing and retention scheme before another vehicle revision. No machining, powered test, human interaction or site work is released.
