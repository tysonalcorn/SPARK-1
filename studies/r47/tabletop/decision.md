# S43 independent tabletop review

**Hold both sample articles.** S43 improves restraint of a *seated* loose rail over the earlier friction-dependent study. The digital constraints do not contain all hardware from loading through removal. Neither sample is a qualified fixture.

## What moves

* The 27 and 29 valid BREP bodies match their ordered bounds. All 60 signed in-plane and upward pure-translation challenges contact at least one remaining bolt or washer with the pins fixed to the plate. The geometric hole allowance is 0.70 mm radially and the nominal overhead gap is 0.75 mm. These values are local to a keeper.
* Remove the station at X24 and rotate the unjoined horizontal member about (160,10), midway between the two remaining bolt centers. The sampled 0.2°, 0.4°, 0.6° and 0.8° positions clear both fixture arrangements, with the cover envelope and the other loose rail where present. At 0.8° each hole shifts 0.628 mm and the free end center moves 2.234 mm sideways. At 0.9° both shanks collide. A local 0.8 mm challenge cannot bound end motion or prove angular restraint. No full rail escape was shown.
* With just its mating screw absent, either corner nut can leave the open rail end despite all six through-stations. The exact end-face outer profile filled and extruded over the full path contains the original nut and reaches 1 mm beyond the rail. No positive volume interference with the rest of the assembly, including the guard envelope, is required over +206 mm X for A or +218 mm Y for B. This shows release into the space inside the cover, not passage through an intact cover. It does not predict spontaneous movement. An unlatched envelope cannot provide secondary containment credit.

## Gate for further design

Provide positive nut end retention and independent secondary restraint throughout pin engagement and removal. Check rail-end excursion, moment, fastener loss, tool force, anchorage, enclosure locking and loose hardware recovery in the actual protected access sequence. Do not infer loading capacity from the unloaded CAD.

Nine early Ø19.5 socket paths clear. The middle panel position hits both skin and guard after installation. Ø4.65 and Ø10 side gauges clear A before B and B last. B blocks A once present. Ø19 cannot enter either path in sequence. A physical enclosure would need a proven protected tool approach and room for a real hand and wrench reaction.

The 972 imposed corner stack rows reproduce a minimum −0.30 mm tip projection and 3.90 mm gross overlap. Require actual [rail](https://us.misumi-ec.com/pdf/fa/2019/2019_US_2686.pdf), [bracket](https://us.misumi-ec.com/pdf/fa/2019/2019_US_2692.pdf) and [nut](https://us.misumi-ec.com/pdf/fa/2019/2019_US_2710.pdf) drawings, thread lead, manufacturing limits, seating and proof evidence before interpreting this as useful engagement. The older panel rail is a separate family.

Run `python3 -B tabletop/check.py` from the review root with CadQuery 2.7.0. The script checks the S43 ZIP digest and reads original geometry without invoking its generators. All positions are in mm. Numerical positive-volume cutoff for conflict is 1e-7 mm³. Results are geometric only.
