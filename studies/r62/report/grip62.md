# G59 independent check • braking at the descending edge

**Keep the six-powered-contact architecture on hold.** On the 138.694 kg V2 sensitivity, all 27 adjustable-drive cases clear G59’s forward 6.35 mm descent screen. At the same transition, at least 9 of 27 fail to deliver 0.05 g when the right leading wheel rolls freely. A separate case giving every wheel a working 6.8 N·m secondary brake, with no motor torque and unlimited tire friction, still fails at least 6 of 27. Both counts retain the 1.5 design factor. The flat-ground single-brake comparison cannot establish edge arrest.

For the hypothetical 12.70 mm drop paired with a 31.75 mm gap, both failure counts reach at least 24/27 forward and 12/27 or 15/27 reverse respectively. Even removing both the 55% center-load ceiling and the 1.5 factor leaves at least **9/27** forward failures with a free leading wheel and **3/27** with all secondary brakes. The latter case needs at least 7.41 N·m per wheel at the worst point if all brakes have the same limit. Reducing the requested deceleration to 0.035 g leaves at least 18/27 and 21/27 forward failures under the original limits. These conditional counts describe a deterministic grid. They give no probability or empirical building measurement.

## Why the edge matters

At the instant just before lower-floor contact, the leading wheel still rests on the upper corner. Its reaction pushes the vehicle forward. With axle overhang q beyond the edge, c = √(1 − (q/r)²), k = q/(rc), and leading vertical load E, this forward force is kE minus the braking tangential effort divided by c. At the 12.70 mm drop q reaches 41.76 mm for r = 75 mm. Both other right-side wheels remain on the upper flat.

Use G59’s 2% downhill, first-order pitch, proportional side demands, no lateral or drag credit and 27 offsets (±24 mm or zero in X and Y, ±2 N·m or zero pitch imbalance). Let V be right vertical load, dV required right braking force, and aV the pitch moment about the middle contact. For half spacing b = 187 mm and center load C, equilibrium gives (2b − q)E = aV + b(V − C). Rear reaction must also be nonnegative. The replay minimizes E subject to these conditions.

* **B** removes leading wheel torque and leaves unlimited torque on the other two. At minimum the floor must supply friction coefficient 1.5(dV + kE)/(V − E). Compare with 0.60.
* **C** gives all three right contacts working brakes. Even ignoring slip, their common torque limit must reach 1.5r(dV + kE)/(2 + 1/c), with r in meters. Compare with 6.8 N·m. The modeled mass excludes additional brake bodies.

Either right-side failure precludes G59’s yaw-free allocation. A pass cannot establish wheel control, torque delivery, tire deformation, dynamic stability or physical capture. Require independent output braking through the transition and support following structural loss. The planar replay reproduces +15.89 mm minimum projected support margin after right-front contact loss and −72.53 mm after right-front plus right-center loss. Shared structural failure therefore remains decisive.

## Replay

Run `python3 grip62.py <G59 study directory>` with `results/states.csv` and `results/paired.csv` beneath it. Input digests are embedded. Column A is the frozen powered profile count from the latter file. The other columns are independent necessary bounds derived from G59 CONTACT and BRAKING assumptions. Forward is +1. No tests or release.
