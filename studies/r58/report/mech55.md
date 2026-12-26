# G55 independent review of the receiver and rear rocker

**Keep motion and physical assembly on hold.** The wider receiver improves bolt loading. The free rear rocker can leave almost all weight on unbraked supports after one side loses ground contact.

## Holding after contact loss

Use the parked B30 case with 5 kg drive allowances, 500 g test load and the signed K55 and rocker changes. Mass is about 110.5 kg before the U53 skin change. For a 2% longitudinal descent, retain all masses, remove ground contact at both arm-side drive wheels, and retain the three nominal passive catches. No CG error or arm load is added.

The front and rear center catches and arm-side bridge define a small-angle support plane. All three reactions are positive. The far front tire is **2.041 mm above the floor**. Rear pivot motion consumes 0.026 mm of the 1.55 mm keeper clearance, leaving the rocker free. The only remaining driven contact is 270 mm from the pivot. With the moving-parts ledger (about 11.66 kg) and ±2 N·m pivot moment, its reaction is just approximately 7–22 N. At friction 0.60 this gives at most **13.1 N against 21.67 N downhill** before yaw or safety factors. The favorable pivot moment needed for scalar balance alone is about 5.87 N·m. Passive rollers receive no longitudinal restraint credit. A larger drive brake cannot restore this missing reaction.

A separate compound challenge removes both center catches, uses +1 mm recess, −24 mm X and Y shifts and −0.05g lateral bias. The far front reaction drops from +8.10 N with a locked beam to a required −3.83 N at the keeper. It reaches zero after 3.74 mm rear movement, before the 5.51 mm limit. That assumed three-point stance is no longer viable.

## Receiver load path

For the original two-wheel arm-side loss alone the study reports the 2 mm demand falling from 36.23 to 16.40 kN. That case retains the center supports. Replaying the inherited 6 kg drive margin case with the same compound fault and fixed axle recovers 4.537 J gravity drop and 806.6 N bridge reaction. This is a separate severity input. The far front unloads after 7.53 mm additional stroke, so the 8 mm row cannot retain that support triangle.

* At 2 mm assumed stroke the 6.150 kN load gives 177.1 MPa nominal net-section bending. Independent complementary-energy equilibrium reproduces the 14.071 kN maximum factored intact-bolt tension at 55% preload versus 21.2 kN proof.
* The fork applies force at Y magnitudes 169 and 221 mm with 23/52 and 29/52 of the load. Their weighted deflection is **1.29–1.49 mm** across the post stiffness range. Maximum tip movement cannot be credited as working stroke. With only this linear compliance and no damping, the energy sensitivity rises to 6.99–7.44 kN and 201–214 MPa. Actual roller compliance, damping, joint separation, stress concentration and deck motion require characterization.
* The 31.75 mm filler has zero nominal vertical insertion clearance. Its X67 bore cuts 0.375 mm into the chamfered edge of the flat face. Verify the post, tube and filler contact patch, tolerances and preload path before crediting compressive support.

The revised articulated case is more severe. At the placed 2 mm condition the force reaches about 7.53 kN. The fallback at 65% preload reaches 23.66 kN per critical fastener versus the same conditional 21.2 kN proof. Elastic response alone raises the load to about 7.86–8.38 kN, or 226–241 MPa nominal bending. The sensitivity uses the supplied articulated energy and static reaction. It does not validate that every input joule acts on a single post.

Require a restrained ground reaction after loss, verified pivot limits and a characterized catch load path. These are digital screens only.

Run `python3 -B mech55.py /path/to/R57` from this directory using the public Q_mass margin case, 6 kg drive and 2 kg growth. Use the extracted G55 tree and the EE55 mass table in the layout given in [REPLAY.md](REPLAY.md). The receiver, mass-change, moving, rocker-mass, impact and joint-summary tables supply the geometric, loading and numerical checks.



