# L9 • Parked head retention

**Independent external support is required before any access, including door removal.** The four B2 stays tie the crown directly to the deck. They prevent yaw. The park screw and travel stop share one lug and fork. No installed independent arrest, lifting rating, service access or operating clearance is established. Keep the complete robot closed, restrained and de-energized. No installed CAD changes.

## Loads and one fastener missing

Use mm and N. Assumed dressed head 5.2 kg at (20,5,980), pitch subset 2.45 kg at (31,−4,1040). Verify both centers after weighing. Touch adds a horizontal 20 N at (193.2,0,1054.7). The 3g × 1.5 cases are exceptional comparisons on a separately restrained fixture only. Vertical values include gravity. The load paths are alternatives with no actuator torque or friction credit.

| Effective case | Deck uplift, one M8 lost, N | Stay tension, one stay lost, N | Pitch torque, Nm | Park shoulder, N |
|---|---:|---:|---:|---:|
| Gravity | 8.97 | 5.33 | 0.144 | 9.44 |
| Touch plus gravity | 40.78 | 32.71 | 2.158 | 141.39 |
| 2g down and 1g horizontal | 65.34 | 40.74 | 2.355 | 154.25 |
| 4.5g down and 4.5g horizontal | 253.65 | 159.34 | 9.947 | 651.64 |
| 4.5g up and 4.5g horizontal | 346.06 | 187.78 | 9.947 | 651.64 |

[Deck reactions](deck-loss.csv) use continuous azimuth extrema from constant, sine and cosine terms for a rigid plane at Z875 in vertical force and two-moment equilibrium. M8 centers are at X±62, Y−136/+138. Without M5 credit, the worst remaining X+62 station takes **346.064 N** after loss of the opposite-Y primary. A hypothetical 2× prying factor gives 692.13 N. Crediting four M5 at X±49 at 10% or 100% relative stiffness reduces direct demand to 283.83 or 155.80 N. These increments exclude preload, thermal effects, separation, stripping, plate flexibility and clamp loss.

[Stay reactions](stay-loss.csv) count one missing crown M4, base M5 or splice M4 as loss of its entire leg at X±76, Y±111. Apply the pitch payload at the lower plane Z883. Equal lateral stiffness and torsion about the surviving centroid give peak shear 17.22 N under touch. Separately extend the weak 6 × 7.6 mm strip at a Ø4.4 half-lap hole over a 97.7 mm cantilever with 6 mm eccentricity and [6061-T6 typical modulus 68.3 GPa](https://online.kaiseraluminum.com/depot/PublicProductInformation/Document/1025/Kaiser_Aluminum_6061_Rod_and_Bar.pdf). Touch gives 0.694 mm lateral drift and 0.00124 mm axial change. Exceptional drift reaches 2.36 mm. The splice comparison adds a local moment couple over 12 mm spacing, reaching 627 N per cap. This strip omits joint slip and plate stiffness. Gross screw overlaps are 10.4 mm into the lower, 6 into the upper and 6 into each tapped lap. Verify full threads, bearing under heads and retention.

## Bearings and motion limits

[Measured seats](seats.csv) and [reactions](bearing-loads.csv) compare NSK alternatives to the modeled gauges. Do not assign these ratings to other BOM items. The shoulders conflict with the catalogs.

| Sealed comparator | Static radial rating | CAD conflict |
|---|---:|---|
| Pitch Y±65.5, [6800DD](https://www.nsk.com/engineering/products/bearings/ball-bearings/deep-groove-ball-bearings/single-row-deep-groove-ball-bearings/6800dd-apn.html) | 840 N | Ø12.8 shim faces exceed the Ø12 shaft abutment. |
| Yaw Z878.5 and 901.5, [6808DD](https://www.nsk.com/engineering/products/bearings/ball-bearings/deep-groove-ball-bearings/single-row-deep-groove-ball-bearings/6808dd-apn.html) | 5,550 N | Interrupted Ø44 shoulder and Ø45 nut exceed Ø42. Check six spindle bores, clip grooves and end float. |
| Pinion Z890 and 896, [626DD](https://www.nsk.com/in-en/engineering/626dd-esm-md.html) | 885 N | Ø8.8 shoulder and Ø8.7 spacer exceed Ø8.5. |

Use the [static comparison](https://www.skf.com/hr/products/rolling-bearings/ball-bearings/deep-groove-ball-bearings/loads) P0 = max(Fr, 0.6Fr + 0.5Fa). Either bearing may take all axial demand. Two pitch reactions include the offset lock at Y−66 over 1,440 directions, 0.25° apart. Shock reaches 131.62 N and exceptional 576.38 N, leaving C0/P0 just 1.46 in the latter. Yaw uses aligned force bounds with separate counter-torque. A 100 N radial belt resultant at Z916 gives 479.50 N shock and 1,381.41 N exceptional. The pinion amplifies the same belt load to 433.33 N. At 150 N its ratio falls to 1.36. Verify belt load, thrust, fits and seal clearance. No dynamic-life qualification.

[Yaw interference](yaw.csv) at +1° is proven by a 0.10 mm radius sphere at (75,115,936). Its center is 1.000 and 0.47355 mm inside the two positive-X positive-Y stays. Both contain its entire 0.004189 mm³ even when a direct common operation reports zero. At 0.01° direct common already exceeds 4 mm³. [Isolated pitch geometry](pitch.csv) shows ±0.563° nominal lash from the Ø5.5 shoulder in the Ø5.8 fork about (37,0,954). The separate Ø4 stop in its slot reaches −9°/+5° about +Y when evaluated alone. [Static forces](lock-loads.csv) do not bound impact. No motion with stays installed.

## Independent catch feasibility

Consider a grounded, captured bench yoke on a separately supported **inert test article**. It needs its own load path independent of B2, fork, bearing, motor and deck screws. Four lower stops alone cannot retain upward, lateral or yaw motion. Positive opposed restraints, stand anchorage, rated reaction structure and a closed fragment enclosure are still required. No support or catch is installed by this study.

- [Straight X entry](catch-access.csv) hits fixed guards. [Y entry](door-path.csv) is blocked by all four doors. In a fixture with door assemblies already absent, CAD shows four 5 × 5 underside lands at X±65 Y±119.5. The swept gauges extend to |Y|194, then rise 18.6 to Z980.6, 0.10 below the crown. Both beam depths clear the remaining rigid parts there. The stand beyond that plane, harness, tolerances and tool conflicts are unverified. This is not an access or extraction sequence.
- [One-stop response](arrest.csv) uses an ideal 74.5 mm cantilever under constant pitch torque from rest. At radius R, driving force Q = torque/R and beam stiffness k = 3EI/L³. From energy balance peak F = Q + sqrt(Q² + 2kQ × gap). Front R28 is worse than rear R102. The table uses [17-4 PH steel at 196 GPa](https://www.atimaterials.com/Products/Documents/datasheets/stainless-specialty-steel/precipitationhardening/ati_17-4_tds_en_v2.pdf). Stops are evaluated individually in the downward direction. Upward reversal still needs separate capture.

| Front beam | Shock N / flex mm | Exceptional N / flex mm |
|---|---:|---:|
| 8 × 16 aluminum | 257 / 0.190 | 827 / 0.611 |
| 8 × 16 steel | 353 / 0.091 | 989 / 0.255 |
| 8 × 24 steel | 561 / 0.043 | 1,384 / 0.106 |

The deeper steel section meets the provisional 0.25 mm beam drift screen in both comparisons but raises exceptional mean pressure to **55.34 MPa** on the small pad. Its 0.421° total pitch demand is below isolated shoulder lash only. Verify local crown bending, actual gap, lock contact and stress concentration before credit. A stiffer fixture can raise peak force further.

### Qualification gates

1. Keep independent full support throughout. Require calibrated mass and center measurements, signed fixture ratings, retained locking, acceptable race abutments and verified gap at each station before authorizing any replica trials.
2. On a contained dummy, instrument each load path separately. Challenge every single fastener loss and stop direction, measured belt forces and power-independent retention. Reject slip, separation, bottoming, permanent set, released parts, guard contact or excessive pressure. Check the loaded seams for probe and hair access.
3. Require total catch travel below all measured clearances including uncertainty, beam flex ≤0.25 mm and independent capture after a single failed stop. Instrument impact before any reliance on the above equilibrium cases. Exclude people from the load zone. No physical work or motion release.

Run `python3 -B geometry.py` and `python3 -B loads.py` from this directory in a scratch copy with the L8 native assembly, S30 positions, L9 CAD and register. CadQuery 2.7.0 and NumPy regenerate the CSV results.
