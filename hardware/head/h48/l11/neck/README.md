# J11 • Lower anchor and passive bench restraint

**Hold both vehicles.** The post change in S33 does not solve the neck anchor problem. The only configuration studied here is an isolated, upright head on a separate workshop support. It still needs independently rated receivers and a third support for transfer. No installed change, free-standing use, access, handling, lifting, fabrication or powered approval.

## What changed

[72 annulus comparisons](roots.csv) use the S30 assembly, S33 Frame exchange and the new bench blocks. S33 retires the four C30 posts and integrates their upper profiles into portal_L and portal_R. Neither exchange moves the six head anchors. The bore surroundings match at all sampled stations. Over the central 9.48 mm of the overlap, the annulus from Ø5.02 to Ø7 is present. At Ø8 minimum coverage is 90.31%, at Ø10 57.31%, and at Ø12 just 37.90%. These volume fractions cannot establish thread strength. Solid bench seats give complete annuli in these four tests and physically intersect the vehicle posts. **Do not install the fixture on either vehicle.**

[fixture.zip](fixture.zip) contains 34 original, ordered BREP gauges in world mm. Pair parts.txt with [register.csv](register.csv). Start with 801 L8 bodies. Replace the four G2 panels and add all 52 L9 occurrences, including the upper screws. Add only the two K10 neck rails. These 851 head-side bodies plus the 34 fixture bodies form the 885-occurrence comparison. Do not include the rest of the chassis. Six A5 gauges stand in for lower U24 screws only on this bench. Fixture mass is 7.511 kg at steel 7.85 and aluminum 2.70 g/cm³ before host, handles or traps.

| Path | Primary P | Secondary C |
|---|---|---|
| Contact | Two K10 rails on four full steel blocks at Z865 | Four catches around the edges of the original 8 mm deck |
| Transfer | Six downward M5 anchors into solid material | 24 mm wide tongues overlap each exposed deck side by 5.8 mm. Side and end stops close horizontal paths |
| Backing | Two dedicated strips, 52 × 420 × 12.7 | Two different strips, 42 × 420 × 12.7 |
| Attachment | Two upward M8s per block | Two upward M8s per catch. No shared anchor with P |

Both paths terminate at separate pairs of Ø11 receiver holes at Y ±191 on each strip. The eight host attachments, registration, reaction structure and independent safety cradle remain unspecified. The deck itself is common. No claim of redundancy for a fractured deck, lost host, mast or failed head stays.

## Fit and access

[90 nominal pairs](joints.csv) involving the new geometry have no common volume over 0.00001 mm³. [110 path checks](paths.csv) include deliberate collisions. [20 additional host checks](host.csv) cover Ø10 host stems, Ø22 underside approaches and the remaining C strip sweep in empty space. A real host, grips and temporary supports could block those routes.

1. The simulated order assumes separate support of every part from the start. Pre-stage each P and C subassembly separately. M8s approach from below with Ø16.8 tool allowance. Integral Ø12 × 3 shoulders enter Ø12.4 × 3.6 recesses in the strips. Do not count on friction or assume the two shoulders seat simultaneously.
2. Six M5 heads require an Ø8 approach before the head deck closes the tool paths. All six late approaches hit the deck. A rated temporary cradle must remain on the head through this dependency. There is no verified transfer from an assembled vehicle. Keep upper restraints, shutter, lockout and loose-part containment.
3. The independent C subassemblies approach along signed X from outside while fully supported. Slots face inward around each deck edge. Raising a seated catch by 3.2 hits the deck. Sliding one catch alone with its shoulders engaged is not a valid path. The first modeled tongue start at |Y|116 hit each B2 stay by 5.2 mm³. The supplied |Y|120 start clears. Fixtures need surveyed positive attachment before transferring any load. Do not remove a restraint to gain tool access.
4. A shift of 0.6 vertically or 0.72 horizontally reaches the intended deck stops. [Fit corners](limits.csv) start with 0.5 vertical and 0.6 side/end gap. Combined limits of 0.08 datum, 0.05 jaw, 0.05 seat and 0.10 drift leave 0.22 vertically. Include rotation, temperature and differential strip deflection in the budget. The wider challenge fouls by 0.08. Measure loaded separation and overlap at all corners.

## Loads and evidence still required

[Thread checks](stack.csv) use ±0.15 length, ±0.10 grip, ±0.20 depth, 0.50 entry and 1.25 incomplete tip pitches. M5 effective minimum 7.75, M8 9.9875 excluding the registration nose. At 0.20 offset M5 head radial reserve falls to 0.065 given assumed Ø9.42 maximum. M8 pilot fit fails by 0.05 for a Ø12.05 nose and Ø12.35 recess. Limit combined pilot pattern error below 0.10 and require measured free seating. Confirm under-head radii, reduced button capacity, full thread/runout, torque retention, loosening, wall breakout and independent capture of every fastener. Trial forces 478.83 N on M5 and 3,500 N on M8 are sensitivities only. The former comes from [K10 lower single loss](https://github.com/tysonalcorn/SPARK-1/blob/7637ac60ade4de3295843c39e505424480a096f1/hardware/head/h48/l10/neck/reactions.csv) with doubled prying. Its unsupported end sensitivity remains unacceptable.

[Energy comparison](energy.csv) challenges one tongue with all 5.9 kg, including rails. For an ideal simply supported strip over 382 mm take I = 42 × 12.7³ / 12 and E = 69 GPa. Midspan static displacement δ = WL³ / (48EI) is 0.136 mm. Own-mass center-load comparisons add 0.035 P and 0.043 C before host compliance. For a vertical drop h, use W × (1 + √(1 + 2h/δ)). At 0.78 mm, effective stiffness factors 1, 4 and 16 give 262, 454 and 844 N. Ideal travel reaches 1.40 mm. A 19 mm eccentricity reacting over 8 mm raises the 844 N case to 2.85 kN at one M8. A 1.2 mm fault reaches 3.48 kN. These are not bounds. Strip holes, impact restitution, rotation, remaining-anchor prying, side impact, actual contact stiffness, cable loads and common failures need separate evaluation.

First require a reviewed host, temporary cradle and measured dummy mass. Future enclosed, instrumented coupon work should verify pullout, bending, support alignment and preload through thermal cycling. On an independently restrained dummy examine one disabled M5, one backing screw and one complete end restraint separately. Reject initial contact, permanent shift, released fragments, unplanned secondary strike, lost engagement, host motion or departure from reviewed force or travel limits. No drop or live test has been performed or authorized.

## Cost boundary and replay

[BOM.csv](BOM.csv) uses the 26-column comparison format. USD 3.60 for six 80/20 buttons is separate from the 12 FR-019 screws and the upper Würth backups. Sixteen Fastenal screws add USD 8.32. Three blank lots total USD 678.11. Combined **USD 690.03** excludes machining, inspection, shipping, receivers, alignment hardware and support equipment. Price comparisons only. The four primary blanks fit a Ø63.5 bar on a 40 × 40 section. The four catches can be oriented with 36 × 73 sections in Ø88.9 stock, two 53.6 and two 69.6 lengths. Confirm grip, kerf, stock certificates, root radii, cutter relief and finish. No vehicle subtotal change.

Use [L9 dependencies](https://github.com/tysonalcorn/SPARK-1/blob/7637ac60ade4de3295843c39e505424480a096f1/hardware/head/h48/l9/replay.md) in a scratch copy. The S33 argument below identifies a separate public checkout for comparing its two alternative portal solids against the retained S30 assembly. Keep assertions enabled.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -Bu fixture.py
python3 -Bu host.py
python3 -Bu compare.py /path/to/S33
python3 -B checks.py
python3 -B prices.py
```
