# Independent L8, EE31 and S31 review

**Keep the robot mechanically restrained and electrically isolated.** These are separate engineering alternatives to the public S30 model. A companion [G32 review](mechanical.md) includes a limited overlay with S31. No combined model, rated fixture, physical inspection, battery service, fabrication, lifting, powered testing or operating approval follows.

## L8 head and service keeper

**The restraint check has a false negative at +1° yaw.** The direct common-volume calculation for `B2_upper_1_1` and `B2_lower_1_1` returned zero. A 0.10 mm radius sphere centred on (75, 115, 936) mm is fully inside each body after rotating the upper member about global Z. Two independent intersections each measure 0.00418879 mm³. This is a lower bound on shared material, regardless of whether a particular CAD kernel returns a larger volume for the full pair. Treat the zero as invalid. Keep yaw and pitch locked. An isolated stay clears one shoulder web by 34.43 mm at 38.5°. That local measurement grants no motion range.

- Replacing all 776 L3 occurrences, including 112 shell occurrences, leaves 1,257 existing solids. Adding 801 yields 2,058. The 236 installed BOM rows cover every head ID once. Total allocated head mass is 4,480.02 g, including 2,262.66 g in group P. The 489 g allowance raises the planned head to 4,969.02 g. This already includes a 169 g pitch allowance leaving 18.34 g to the provisional 2,450 g pitch budget. Weigh the guarded and wired head before crediting any margin. This excludes the 97.99 g service tool. There were 118 head-to-body solid comparisons at park with zero intersections above 0.00001 mm³. These tests omit internal motion, wiring and deformation.
- All eight straight deck drivers collide with a guard quadrant. The four M8 tips finish flush. A 1 mm projection beyond the plate hits four posts at M8 and two at M5. The screw gauges provide no usable thread or tool rating. Require a supported, staged deck inspection ahead of guard closure. At +0.25° the separate yaw and pitch collisions are 101.06 and 1.86 mm³.
- The keeper catches nominal screw heads. The example parked M2 head has **0.10 mm** axial clearance to the gate. A 0.20 mm inward perturbation creates 0.403 mm³ interference. The modeled full-diameter M3 pin has 0.20 mm clearance at the gate. A 0.25 mm axial shift or a 1° gate error interferes.
- **Separate allowable travel from a lockable position.** Lid and tab bore radii of 1.68 and 1.70 mm admit at most 0.38 mm total straight-pin offset with a 1.50 mm pin radius. The 3.75 mm low-rise case is 0.50 mm off the 4.25 mm datum. It misses by 0.12 mm even with ideal pin float. A threaded tip passing cannot prove shank seating. Measure both tabs and the actual retained shank. Use the measured alignment window with positive margin after tolerances.
- At four sampled poses the unpinned gate can rotate back toward open. Require a second holder for torque, captive parts and positive angular retention before disengagement. An independent enumeration reproduces the six axial ranges at 1,024 tolerance corners. The 482 supplied keeper comparisons include 76 expected blocks. These are separate from the pin alignment challenges. The worst assumed capture thread overlap is 0.55 mm, just 1.375 pitches. Demonstrate pullout margin, fragment containment, flex, full-form engagement and loss-of-holder response on a contained surrogate before service review. Keep badge service workshop-only.
- Ten stored print meshes matched their hashes and triangle counts. Eight historical jobs need review and two carry path-only labels. No fresh slice or printer-fit approval. In 10 of 64 electrical cases, loss of limits exceeds the 4 A planning screen. At 85% efficiency and 0.15 Ω, the lost-limit case needs 5.089 A at 20 V and **5.710 A at 18 V**, both above the nominal 5 A contact comparison. The dedicated return sees the same current. Require actual DC ratings, independent protection, heat and loss-of-power tests as well as guard and privacy checks.

## EE31 fixed battery

**The pack cannot rise straight over the pan rim in the retained frame.** The 26 mm lift needs more than the 15.06 mm overhead. The pack intersects both upper ribs and the tray frame. All four straight Ø14 mm lower driver gauges intersect the S30 crossmember. These joints would need prior subassembly or a separately verified alternate tool.

The upper bridge is a separate access case. Four horizontal Ø14 × 205 mm stems clear once the front and both rear leaves are absent. With the leaves present each conflicts by at least 415 mm³. An independent 42 × 36 mm rounded cut in a copy of the front leaf gives the charge gauge 3.00 mm clearance while the service gauge still intersects 4,795.2 mm³. The opening is absent from the installed panel. The charger output descriptions disagree. Require matched factory drawings, polarity, positive isolation and a guarded disconnected state before reconsidering.

A possible service direction is the **complete supported cassette toward +X**. As a digital clearance challenge, exclude the three bay leaves and four anchor gauges, with the pack disconnected and capped. Retain the remaining 25 envelope solids. Their rectangular swept bounds clear the other 1,986 retained objects for 5.5 mm upward, then 340 mm forward. The opposite direction sends the charge housing through the rear rail by 1,298 mm³.

This hypothetical path assumes the holder can reach the cassette before release. Prove independent full-load support, controlled stops, captive anchors, disconnect and re-cap access, pad preload, thermal space, isolation and harness parking. It does not include a human hand, lifting device, anchored cable or fault load. The 716.99 g metal estimate omits the battery, cables, housings, guards and other allowances. Retain the fixed-pack service hold.

A separate check models one 5.5 mm return at Y76 with a 36 mm bend. At the planned 20 mm stroke the rigid return clears the leaf. Use a continuous sweep for changes. The straight end can clear again after crossing the leaf while the bend still intersects. Actual lead motion, strain relief and breakout position remain unqualified.

| Electrical comparison | Independent result |
|---|---|
| 72 static cases | All six overlap points exceed 12 A, spanning 12.63–19.83 A. No controller or hardware exclusion is verified. |
| Staged at 205 mΩ | At 25.6 V changing the overlap to a stationary 46 W plus 171 W case reduces 16.165 A to 9.402 A. The latter at 24 V draws 10.205 A with bus and drive at 21.908 and 21.097 V. Keep torque disabled. |
| 720 Wh at 75% usable | Survey-only gives 2.581 h. Mixed demand of 176.14 W gives 3.066 h at 25.6 V and 125 mΩ. Only 3.60 W of constant additional bus demand fits the three-hour target. Adding 5 W gives 2.975 h. |
| 205 mΩ common resistance | At 25.6 V the same duty gives 2.980 h. At 24 V the arm proxy reaches 10.73 A and 21.80 V, outside the planning limits. The 10 A arm boundary occurs near 25.44 V open circuit. |
| Extra 130 W through an 88% converter | Peak 16.19 A. The resulting duration is arithmetic outside the power limits. |
| 22 mF at 29.4 V | 9.51 J stored. Even ideal 2 A charging takes 323.4 ms. No precharge component or cutoff has been qualified. |

The fixed-voltage cases do not integrate state of charge, sag as a function of temperature, ageing, contactor delay or regenerative current. Reconcile Pi, sensors and head allocations once per bus before combining estimates.

## S31 structural alternative

**Reject the direct cheek arrangement for assembly.** The 84 study solids describe a proposed change to S30. The signed mass changes reproduce all 18 ledger rows. The nominal base-target estimate rises from 64.338 to 65.595 kg. The wide stressed target reaches 76.716 kg. Arm arrest and external support remain unresolved.

- Four M12 heads touch the wheel envelopes. Moving the tire envelope inward by just 0.10 mm creates 5.748 mm³ interference per head. Eight M8 heads have 0.0625 mm of air to their modeled seats. Establish real bearing contact, shank length, thread engagement and retained preload before crediting the joint. The fit tables record ten rear skin clashes totalling 3,411.08 mm³ and 18 obstructed tool paths even after excluding the reserved volume. Keep both lower rear panel print studies on hold.
- With R1 absent and the compressive R0 reaction shifted −10 mm, the wide 54.677 kg upper model gives L0 uplift of **9.819 kN at Z147**, 8.472 kN at Z208 and 6.109 kN at Z315. The inherited 9.50 kN comparison is insufficient as a common upper bound. Use the proper cut and load path at each joint. The Z147 comparison is a reference plane, not an installed S31 joint rating.
- In the restrained face comparison with R1 and the aft low left flange bolt absent, the −24° sample produces 1.689 kN tension and 13.519 kN shear on the same aft high bolt. The combined value is **23.477 kN against 21.2 kN conditional proof**. The 4.021 kN group tension peak occurs separately. Retain the simultaneous terms. The artificial 3 g horizontal and vertical loads with 1.5 factor require outside restraint. This two-loss fixture example establishes no wheel operating limit, floor traction or single-fault braking capability.

### S31 fixture and battery overlay

[Additional replay](support.py) · [Recorded output](support.txt)

The upper post load passes through the keys into a thin slotted section, then through the inner plate, sleeves and wheel interface. Clamps receive no friction credit. There is no demonstrated path through the skin or an independent restraint. Fit records show 34 of 40 tool paths obstructed when the 16 additional reservation-only conflicts are included. The priced stock subset sums to $916.90 with three open entries.

- The undrilled cross-section immediately below the first key was sampled at Z310 in the actual left post model. A 6 mm projected strip through one side of its centre cavity yields 15.066 mm² at a centroid 2.261 mm from centre. For two equally sharing keys under 6,108.772 N, with two opposed wall reactions balancing a load 11.5 mm off centre, the near-wall pressure is **617 MPa**. Only crediting 1.565 mm of land per wall raises it to **813 MPa**, or 1,625 MPa at one key. The 172.37 MPa comparison would be reached near 1.71 or 1.30 kN respectively. The actual contact patch, key bending, clamp stiffness, extrusion web profile and material bearing limit are unverified. Neither projected area is an allowable rating.
- Place 47.986 kg at the nominal upper centroid and the remaining mass of the 65.595 kg package at X −257, Z0. With 3 g forward and 3 g down, even about the optimistic X240 support, the missing moment is **210.234 N·m** before comparison factors. A purely vertical tie with the full 497 mm lever would need at least 423 N in this nominal case. Other mass cases differ. A real fixture must also resolve horizontal load, torsion, local attachment and fault reactions. Do not transfer these forces to a tire, service tool or unqualified shell.
- The overlay is an insertion study only. None of the 1,596 S31–G32, 2,436 S31–EE31 or 551 EE31–G32 static pairs have detected positive intersection. Replace the 59 superseded frame bodies and 44 original battery bodies, apply the G32 substitutions, exclude three leaves and four slot anchors, and keep the lower screw heads on the moving group. Screening 25 swept boxes against 2,019 objects in each stage shows initial pan contact on two ribs. The **1 mm** minimum applies to the forward 500 mm stroke at 6–7 mm lift and ±2 mm lateral movement. Lower screws approach the rib at the low end. The service guard approaches the return at the high end. A 1 mm rise and 24 mm stroke yields 28.70 mm³ of actual head interference. At 8.25 mm rise, 108 mm stroke and +2 mm lateral offset, the guard overlaps the return by 12.08 mm³. These are competing constraints. Qualify a guide that controls height, roll and sag together, plus support and capture before disconnect or release. Retain the workshop-only hold.

## Reproduction and provenance

[verify.py](verify.py) contains original offline calculations and geometry challenges. [output.txt](output.txt) records the reviewed run. [inputs.sha256](inputs.sha256) identifies the relative source inputs. The study packages are separate candidates. Obtain the matching project versions before replay. The four switches work independently, so checks can be run as individual packages become available.

Run from the S30 project root with Python 3.12, CadQuery 2.7 and NumPy, with assertions enabled. Set the variables below to the corresponding candidate directories. Use the checked-in results directly. Regenerated STEP files may have different headers.

```sh
HEAD_STUDY=hardware/head/h48/l8
EE_STUDY=hardware/electrical/fixed31
FRAME_STUDY=studies/s31
python3 -B validation/review31/verify.py --head "$HEAD_STUDY" --power "$EE_STUDY" --bay "$EE_STUDY" --frame "$FRAME_STUDY"
python3 -B validation/review31/mechanical.py studies/g32 --frame "$FRAME_STUDY"
python3 -B validation/review31/support.py "$FRAME_STUDY" --mechanical studies/g32 --bay "$EE_STUDY"
```

Inputs are the project-authored S30 native model and register, L8 head and keeper, EE31 clearance gauges and modeled load tables, and S31 direct structure and reaction tables. The review uses no supplier geometry, operating code or hardware interfaces. The input digest list also includes the companion review sources. Check it from the assembled project root with `sha256sum -c validation/review31/inputs.sha256` when all four study directories are present. External packages retain their own licenses. Numeric CAD results can vary by kernel version. An unexpected zero at a restraint requires an independent check.
