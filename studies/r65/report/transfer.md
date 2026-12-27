# Power tray and assembly order

**Block removal and handling.** The thermal, live-isolation, connector, restraints, end stops and load ratings are open. The following are digital design checks only. [Station ledger](match65.txt) · [STEP/BREP cross-check](pan65.txt) · [tilt receipt](fixture65.txt) · [support recheck](service65.txt).

## The two clearances describe different hosts

EE64's rear extraction study uses a five-millimeter raise, removable clips and a 500 mm rearward sweep. Its straight and one-axis enlarged boxes are clear of the K model. Both HG motors obstruct the path. On the EE64 bed at the lifted height, an imposed ±0.35° rigid pitch about the tray envelope center intersects the bed. A real tray has to rotate about a contact, lift, deflect or jam. Vehicle clearance by itself proves none of these. Losing the rear bed fails the ±20 mm projected center test at 499 of 501 positions, starting 2 mm out. At 329 positions there is no qualifying contact.

I overlaid the original EE64 fixture with both native S60 lower models. U retains the clip axes, and all three bed gauges clear. B has both crossbars shifted. The original middle bed occupies **40,320 and 38,080 mm³** of rail metal. The two pairs of driver wells need X corrections of **+23 and −22 mm**. The B design's vertical extraction of 14 pieces, with several fasteners omitted, is a different path from the EE64 rear transfer of four pieces. Never concatenate the two sequences. In the vertical case all 43 nominal pack positions clear but 12 of 64 offset positions hit. The 8.547 kg tray assembly and the 44.798 kg B lower module require independent support.

## Split support comparison

Instead of a middle jack in the occupied interval, I screened two banks of bed strips, each with both lateral and fore/aft support, applied to the same level tray. A 100 µm underside slice is solid over the tested strips. One bank uses transverse bands 25–37 mm either side, the other 42–54 mm. The two original adjacent crossbars determine the fore/aft gap with 4 mm nominal rail clearance. Each bank would need a separate supporting frame, synchronized lift, positive retention and anti-runback. None is installed or rated.

| Host | Rear end / forward start, mm | Worst longitudinal projection, nominal edges | With opposing 2 mm edge errors |
|---|---:|---:|---:|
| U | −72 / 49 | +2.5 mm | **−1.5 mm** |
| B | −49 / 27 | +47.5 mm | +43.5 mm |

The critical instant is loss of the final 5 mm of forward engagement. The independent calculation uses ±24 mm center uncertainty in each axis, a 2 mm longitudinal reaction inset and level rigid contact. The inner and outer surviving banks have only 5 and 22 mm transverse center margin after 2 mm error. Neither result includes inertial loads, deflection or a real sliding bearing. The modeled banks have no connecting yokes, guides or stops. Their cost is outside the hardware scenarios. On U, a separate insert between the original bars remains worth evaluating. On B, carry the split-pad idea only into a detached fixture study, not into a vehicle build. Each bare bank clears both nominal lower frames. The four-piece sweep volumes clear the lower frame after the modeled exclusions. Tool relocation, full-depth access, occupied pads during rotation and the actual supported carrier path still have to be solved together.

## Assembly gates

Require a rated fixture, independently restrained load and proof of isolation before considering any service order. Maintain access to the bare receiver first. S60 shows zero early conflicts in 48 driver checks, then 28 blocked after closure, and 24 blocked of 40 auxiliary approaches. A nominally clear hub slide in 444 sampled positions and 64 fastener positions cannot establish keyed retention or safe field service. Keep bench-only operations identifiable and the exterior removable. Pin fixation, shoulder seats, keeper engagement, harness parking and guarded extraction need matching as-built datums. No pulling on leads or relying on friction as sole retention.
