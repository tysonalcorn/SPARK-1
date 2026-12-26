# Q2 screw-change study

**Detached overlay only.** S46 and procurement are unchanged. This tests rotational registration during handoff at Q2 station 1. The strip still needs axial retention. The pickup, guard, head and robot remain on hold.

## What changes

Two Ø3 integral posts on the inner panel face index a 30 × 9 × 5 mm metal strip. On the local 254° radial line, the face sits at X143 and the post centers at Y±11 and Z923.65 mm. Each has a 2.5 mm straight land and a 0.5 mm tapered lead. The +11 station uses a Ø3.24 round bore, the −11 station a 4.24 × 3.24 obround along Y. The shorter wall from slot to strip end is 1.88 mm. The two tapped locations remain at Y−4 and +4. The interface transfers attempted rotation by post bearing against metal instead of relying on screw friction. Added mass for this station alone is 4.58 g at solid PETG and steel densities.

The six ordered solids in Q2-key.step and Q2-key.brep show the strip under its M3 lock with the M4 blank removed from station 1. The opposite pickup is unchanged. These coordinates are only for design review.

## Geometry and adverse cases

* With the M3 centered, the former flat seat allowed ±2.2° of roll and 0.3072 mm of M4 shift. The proposed pair permits ±0.45° in CAD and blocks both signs by 0.5°. The ideal first contact of the round land occurs at 0.458°, corresponding to 0.064 mm M4 shift.
* At −2.2°, the whole-part Boolean missed the round post. The 2.48 mm isolated land recovers 3.071 mm³ overlap, consistent with 3.096 mm³ from the independent 2.50 mm circle calculation. Both directions are blocked. Use the land check to interpret roll.csv.
* Allowing in-plane float, the centered pin pattern at 0.12 mm radial clearance limits rigid rotation to 0.625° and M4 error to 0.1701 mm. This leaves about 0.130 mm for remaining location errors against a 0.300 mm through allowance. The two hole axes are between the posts, so transverse error interpolates between post errors. Longitudinal error is bounded from the round post, including the cosine term. See budget.csv. Thread lead, flatness, printing scatter and loaded compliance are outside that bound.
* Detached radial loading cleared at center and ±0.10 mm lateral displacement. A 0.13 mm shift fouls the round post. With that datum centered, +0.50 mm pitch change clears the slot and binds the pair of plain holes. Nominal strip and shell substitutions show no interference in 22 component samples from seated through 390 mm outward travel on the 2,035-body reference. No extraction fixture was substituted.
* Loss of axial seating matters. A 2.96 mm stand-off permits ±2.2° again even with the M3 center fixed. Provide positive axial retention and a verified seated-state check. The strip must be located before the lock, blank and cover in any future bench study. Gauge both pilots, slot and bores, assess print orientation and root strength, and verify creep, thermal bias, misuse and single-retainer loss on a contained coupon. No material or service qualification follows from this screen.

## Replay

From this folder run `python3 -B keyed.py ../collar . ../results/S46-full.zip` with CadQuery 2.7, followed by `python3 -B reserve.py .`. The scripts pin original inputs, rebuild the detached CAD, reimport STEP, and write the tables. Compare solid geometry because STEP timestamps change. This overlay does not address the shoulder-web obstruction, pickup pin clocking, strip pullout, or independent support.
