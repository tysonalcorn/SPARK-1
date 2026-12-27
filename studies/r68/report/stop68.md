# R68 · Offset wheel B and independent restraint

**Keep B as a packaging study.** Distinguish losing drive torque while the tire remains seated from seizure or losing support. Neither the gearbox lock nor the offset ear establishes a stop and hold after mechanical separation.

Run `python stop68.py RESULTS` with G66’s `mass.csv`, `each_corner.csv`, `roof.csv` and `travel_stop.csv`. The replay resolves the four spring reactions by heave, pitch and roll, adjusts an excluded corner to zero reaction, and bisects the balanced torque bound. All 1,440 recorded stability and balance decisions match. The parked cases span 129.75–137.15 kg on 2% grade, with 180 N/mm springs and 0.60 uniform grip or 0.20 on the right. Counts describe sampled calculations only.

* **Open drive.** At 0.02 g both floors allow 48/48 mathematical straight stops with peak required wheel torque up to 3.72 N·m including the 1.5 factor. At 0.05 g split grip permits 33/48. This assumes instant, continuously adjustable braking at surviving contacts. The 2 N·m static reference establishes no independent wheel-side dynamic rating.
* **Jam.** At either deceleration, both floors give 0/48. Imposed sliding drag cannot be balanced using braking alone. With support gone, even dry right-front loss gives 0/12 at 0.02 g. Eighteen damaged-tire rows admit two tripod reactions differing by up to 21.52 N at the damaged wheel. The alternative equilibrium and a lateral CG correction from roll do not change the sampled pass counts.
* **Timing.** At 60 mm/s with 250 ms delay and subsequent net 0.02 g deceleration, G66’s 24.18 mm assumes constant speed during delay. Unopposed gravity on that descent increases travel to 51.43 mm before allowing for brake buildup, slip or yaw. Neither is a clearance guarantee.
* **Capture.** For 675 N settling 4 mm over a further 2 mm arrest, the assumed triangular peak is 4.05 kN. One tie takes 22.30 kN before preload against 19.50 kN conditional proof. Equal axial sharing with 8 kN preload and offset shear gives 1,098 MPa combined versus 970 MPa reference. The peak shape and joint stiffness are unverified.

Require independent loaded-wheel retention, measured fault response, controlled arrest, static hold and restrained recovery. No traversal or fabrication qualification follows.
