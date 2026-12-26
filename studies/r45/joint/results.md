# S41 independent corner review

**Hold both assemblies.** A detached pair of short profile samples meeting at one corner is the smallest useful future fit article. It needs a separate approval and independent support for both samples, including loose hardware containment. No assembly, torque, load, fabrication, purchase or powered work is authorized here.

From the R45 review root run `python3 -B joint/check.py` with Python 3.12 and CadQuery 2.7.0. An optional argument supplies the S41 archive. The check reads the actual U BREP and the bracket perturbations independently of the geometry generator.

```text
S41 39121fe2dd702beaaa3b7efb63d26131670083da924e2da9b776dfc826714c91
Digital millimetres and mm^3. Unqualified, no physical release.
U solids 348 corner groups 28
Axis 10.650, nominal nut-tab gap 0.186177, axis 11 overlap 0.00971591
Yaw first tab 6.147211 deg, first proxy wall 6.783077 deg
Equal axes, wide head and free yaw to wall: 10.500000 < d < 10.617608, best symmetric half window 0.058804
6.50 deg: nut-tab 0.000007374, nut-rail 0.000000000
6.75 deg: nut-tab 0.000035824, nut-rail 0.000000000
7.00 deg: nut-tab 0.000098930, nut-rail 0.005483806
Nut-tab >1e-5 at +/-6.75 deg: 112/112, min 0.000035824, max 0.000035824
Bracket lateral failures: 24 reported, 36 through lip, of 144
0.10 mm and 0.50 deg, nominal grip: near margin 0.003819, far margin -0.009366, rib overlap 0.001159684
Lowest gross tip past nut 0.050, lowest floor gap 1.040, gross nut pitches 3.75
45 deg web alternative: square edge shortfall 0.060660, 2 deg slope across lip bearing span only 0.065302
```

## Findings

* For a centered nut on the modeled flat lip at the proposed 10.65 mm axis, the free rotational path meets the assumed tab taper before the proxy slot wall. This is a possible interference during take-up. The 6.50° case is below S41's volume reporting threshold. Both yaw signs at 6.75° intersect every gusset on both legs. The analytic interval assumes equal axes, a Ø9.50 × 2.75 mm cylindrical head comparison, and nut yaw all the way to that proxy wall. The interval is a sensitivity result. It does not specify a machining setting or prove the nut actually rotates that far.
* The lateral calculation in `fit.py` uses only the 3 mm grip as a lever. Carrying the same adverse tilt through the entire grip and lip, with projected shank radius, rejects 12 additional rows. One representative nominal grip BREP check about the screw bearing plane verifies actual shank contact with `rib_-1_218`. Threads, head lift, flexibility, nut tilt and self-alignment would couple these degrees of freedom. Counts describe perturbations, not probabilities.
* The [14060](https://8020.net/14060.html) calls for two [75-3581 sets](https://8020.net/75-3581.html) per angle, so 28 angles use 56 sets. Each includes one [11-5308 M5×0.8×8 screw](https://8020.net/11-5308.html) and one [14122 end-loaded, stamped 9×9×3 mm nut](https://8020.net/14122.html). Keep those constituent quantities inside the set. The [20-2020](https://8020.net/20-2020.html) lists 2° Drop Lock. The last line above compares a hypothetical 2° plane across 1.87 mm and a separate 45° web interpretation from the [section drawing](https://image.steinerelectric.com/8020/20-2020_Dimensional.png). Neither is an extra tolerance to subtract from every result. The square lower edge already conflicts in the alternative web interpretation at zero yaw. Actual edge relief, radii and flank section determine which contact occurs first.
* For a later qualified loose-corner study, document the end-loading order before closing either slot, a controlled nut position and positive anti-rotation during screw start, both driver approaches and full seating without tab binding. Compare both aperture datums, the entire lip, countersurface, stamped edges, runout, start and complete thread purchase, bottom clearance and contact marks on the same supplied set. Require measured positive margins across tolerances and supplier criteria for allowable engagement, locking, torque and load. A 0.05 mm adverse gross projection alone establishes none of those. No preload, structural restraint or strength credit follows from this geometry.
