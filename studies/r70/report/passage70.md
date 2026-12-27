# Why the new wrist still cannot complete the door sequence

Moving the contact insert in yaw and roll removes the centered overlap in a specific inclined lever pose. It does not provide a safe transfer to passage. The [native tool check](witness70.md) also finds that a small rigid tilt or side displacement consumes the nominal clearance.

* **Approach.** The supplied 200 neutral-start paths each have a retained-body interference witness, 136 at the leaf and 64 at a wall. Of 60 preangled samples, 59 report a positive hit. None finishes inside the ±2° heading band. These are checks of the supplied scene records. The full scene is outside this subset.
* **Release.** The one sampled opening with no reported retained-body hit finishes at a 131.498° vehicle heading. At 10 ms into an illustrative 15.6°/s closer return the handle center moves 1.8865 mm while each liner opens 0.4 mm. The fixed tool reports 193.16 mm³ combined overlap. Even ideal following then puts the tray 419.56 mm³ into the wall at 11.2 s. These are separate conditional tests.
* **Arm load.** The nominal lever moment screen at a vertical 22.2 N challenge gives 8.078 Nm against a 5 Nm comparison. Omitting a 550 g brake proxy still gives 7.302 Nm. At 10 N the former case gives 4.711 Nm, without resolving the door path. Vertical lever force and sustained leaf force are separate. Do not treat the illustrative vertical challenge as a universal door or fire-door rating.
* **Timing.** Even at zero skew the 630 mm body plus a 190 mm wall needs 13.67 s at 60 mm/s. Only 390 mm could be traveled over the assumed 6.5 s return. Neither the nominal timing nor a fully closed angle establishes latching.

## Which transfer to test next, digitally

We integrated 30 pairs of limiting trajectories independently by fixed-step Runge–Kutta. At each sample, choose the derivative extremum over 301–707.4 mm effective reach. Split the lever return at 5° and 15° of leaf opening. All extrema in the three output stages agree within 0.000006°. The endpoint calculation assumes fixed final contact and applies a transverse correction only once the leaf is fully open. It does not rule out earlier changes in lateral position or a different contact path.

For an 812.8 mm example opening at a 930 mm lever, straight entry requires a minimum 150.21 mm transverse correction to align on push and 313.25 mm on pull. At ±2° final heading the right push corridor offers only 23–94 mm in the relevant direction. The left pull needs at least 788 mm against a gross 704 mm reach. The 914.4 mm straight starts also miss. Test a prepositioned offset and a measured load transfer before the jaw opens, with an explicit swept return, independent fail-release, stop, recovery, approach, clearance of other users and verified normal closure and latching. Include both hinge sides, pull, push, ordinary exit hardware and conflict-free escape. A separately authorized existing door operator is its own route case.

Only consented normal-use mock geometry is studied here. Mark unresolved passages unavailable. No wedging, disabling a closer, access bypass, obstructing egress, emergency use, powered trial or autonomous navigation is approved.


## Wheel demand in the angled opening

Using G69D's separate 160.696 kg parallel-drive comparison and S65 contact increments, the ideal center drifts only 0.054 mm sideways. The two axles nevertheless need 282.36 and 282.26 mm cumulative lateral scrub. Even granting instantaneous acceleration, a 60 mm/s bound on each wheel line gives at least **28.63 s** just to open the leaf. At 20 mm/s it is 85.89 s. These are discrete idealized estimates without safe-stop, verification or passage time.

The 22.2 N pull plus separate vertical challenge gives 4.99 Nm peak without scrub and 10.85 Nm with the modeled 0.12 scrub setting. For the latter all 120 posed contacts pass the uniform 0.6 grip comparison while none passes with the right side at 0.2. The [independent calculation](turn70.py) checks 30 separate instantaneous force envelopes. The drive comparator already fails mechanical fit. These results neither establish that an installed robot can open a door nor warrant forcing a door against resistance.
