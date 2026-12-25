# Reactions and limits

[Decision](README.md) · [Review questions](review.md) · [Materials](sources.md)

## Locate the reaction before sizing a joint

[boundary.py](boundary.py) resolves three surviving vertical reactions for each loss of a corner in six mass states, including pack removal. The [144 governing rows](results/boundary.csv) give the worst direction analytically. All entries below are **required hold-down in newtons**, including a 1.5 comparison factor.

| Case | S30 post Z208 | S30 lower Z147 | Wider ideal cut Z147 | S31 key Z315 | S31 lower Z158 |
|---|---:|---:|---:|---:|---:|
| Gravity | 175 | 175 | 167 | 171 | 141 |
| Gravity and 0.45 m/s² braking | 291 | 311 | 271 | 253 | 237 |
| Gravity and 22.2 N horizontal at Z1219 | 478 | 496 | 413 | 442 | 368 |
| 3 g horizontal and 3 g down | 8,125 | 9,439 | 7,327 | 5,897 | 6,707 |

The push sensitivity sets no permissible door force. Braking and contact are separate cases. The 3 g case totals 3 g vertically and represents an imposed restraint challenge without a measured shock history.

For support half spans a and b at height h, let (x, y, z) locate the group centroid, V the vertical demand and U = mass × acceleration × (z − h) + contact force × (1219 − h). Form the matrix with columns (1, X, Y) at the three survivors. Solve against (V, Vx + U cos θ, Vy + U sin θ). The script checks equilibrium and the worst unshifted corner against 0.75 × [V (|x|/a + |y|/b) + |U| hypot(1/a, 1/b)]. The factor includes 1.5. Negative reactions need mechanical attachment.

- S30 uses X ±62 and Y ±125 mm. At Z208, subtract the lower crossmember and adjust the broad allowance as in the [published calculation](../../tools/loads.py). The lower cut keeps the full supported mass. Widening only that ideal cut to ±94 and ±114 reduces its peak by 22.38%. The narrow post above still sees the original reaction.
- S31 uses [recalculated masses](results/states.csv), including the full inner plates in the upper group for a rigid transfer sensitivity. This simplifies the distribution of inertia below the first shoulder. X ±94 and Y ±138.175 at Z158 define the lower plane. The ideal reactions do not resolve local spacing, clearance or plate bending.
- In [positions.csv](results/positions.csv) a compressive survivor on a 40 mm post may shift ±10 mm along X. At Z315 the worst case loses R1 and moves R0 contact −10 mm. L0 requires 6,108.772 N. The [S30 comparison](../../validation/face.csv) at Z208 reaches 8,371.851 N. Cut height, supported mass and geometry differ. Projecting the S31 group back down to Z147 under the same shifted-contact assumption gives 9,819.135 N at L0. That value is a reference reaction, separate from the 6,707 N lower-plane calculation with wider axes.

## Floor equilibrium

Take the foremost caster sweep at X240 as an optimistic contact. Put every kilogram outside the supported group at X−257 and Z0. At equal forward and downward factors the ground resultant X is bounded below by [m(x + z) − 257(M − m)] / M. Here M is vehicle mass and m is supported mass. The unbalanced pitch moment is 3g M (X − 240) / 1000 in N·m, before the 1.5 comparison factor.

| Nominal, battery installed | Minimum resultant X | Beyond sweep | Minimum missing moment |
|---|---:|---:|---:|
| S30 | 360.0 mm | 120.0 mm | 227.2 N·m |
| S31 | 348.9 mm | 108.9 mm | 210.2 N·m |

All [12 combinations](results/floor.csv) need an external reaction. Real contacts can lie further inboard. This is a lower bound on a missing moment. Actual restraint locations, shock, transient pitch, slip, diagonal support loss and tether loads still require independent analysis. It gives no fixture rating or safe driving speed.

## Upper attachment

[upper.py](upper.py) checks eight shoulder stations at Z315 and Z610 plus 26 M5 clamps against the original register. The clamps and skin receive zero friction credit. The M5 through-slot rows in [upper-joint.csv](results/upper-joint.csv) are hypothetical. The short screws cannot act as fitted through-pins.

In a minimum-strip model the left post has two 1.565 mm lands at 5.755 mm center spacing. The effective force line is 8.6225 mm outside the first center. For n equal Ø6 keys, near-land pressure is (F/n)(1 + 8.6225/5.755)/(6 × 1.565). At 6,108.772 N the proxy gives 812.64 MPa for n = 2 and 1,625.27 MPa for one key. The pair crosses a 172.37 MPa material comparison at about 1.30 kN. An idealized alternative includes area beside the Ø4.19 center bore. One projected wall has area A = 6 × 3.66 − π × 2.095²/2 = 15.066 mm². Its centroid lies c = (3 × 3.66² − 2 × 2.095³/3)/A = 2.261 mm from the center. With two keys, (F/2)[1 + (11.5 − c)/(2c)]/A still gives about 617 MPa. Both approximations compare with material yield only. No supplier bearing, fatigue or pin rating is established for the drilled slot.

The [section table](results/upper-section.csv) illustrates sensitivity to load spread. For an independent 5.9 kN lateral challenge a full 295 mm strip gives 92.3 MPa weak-axis bending. A 60 mm strip gives 453.6 MPa. The additional 8.372 and 9.50 kN rows retain the S30 comparison loads. Combining lateral and vertical extremes is a sensitivity bound. Local toe contact, torsion, transverse tie loss, post flex and clamp scatter remain open.

## Sleeves and wheel interface

[wheel.py](wheel.py) and [sleeves.py](sleeves.py) each use 4,333 rows per support pattern. Six mass states cover gravity, horizontal 1–3 g with 1 g down, 3 g with 3 g down, and reversed 3 g vertical. Azimuths use 2° increments plus one adverse direction for the wide pack-in state. Equilibrium distributes loads using equal stiffness among intact stations. No actual joint stiffness is established.

For the [tube screen](results/sleeves.csv), assign zero stiffness credit to caster end ties. Compare one-end bending with compression and a separate ideal fixed-end estimate. In the [wheel calculation](results/wheel-peaks.csv), independently remove an M8 at the motor face. Use positive tension T and shear V on the same fastener in the same case to form √(T² + 3V²).

| Support condition | Sleeve equivalent, MPa | Motor bolt equivalent, kN |
|---|---:|---:|
| Intact | 341.7 | 7.463 |
| One station absent | 618.9 | 13.387 |
| Local loss alone, one sleeve or one face bolt respectively | 649.9 | 13.013 |
| Station plus local loss | 1,114.9 | 23.477 |

The columns describe distinct models. Either single loss exceeds the conditional 414 MPa sleeve comparison. The motor result above the conditional 21.2 kN proof comparison occurs only under the combined challenge. At −24°, with R1 and the left aft-low bolt absent, the left aft-high fastener carries 1,689 N tension and 13,519 N shear. The 4,021 N peak axial column is a different extremum. A sampled maximum is a lower bound on the true directional peak.

Separate [wheel contact examples](results/wheel-flange.csv) apply force at the tire. Case B uses 650 N vertical, 100 N lateral and 26.28 N·m divided by the 70.5 mm radius. The resulting 1.009 kN peak equivalent after one bolt loss cannot qualify the fixed-face case, tire traction, braking, wheel bearing, motor capacity or thread engagement.
