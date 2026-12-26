# Support, brake, power and integration limits

## Weight and package

The primary comparison is **[integration.csv](integration.csv)**. The [S44 cases](S44-transfer.csv) and [fairing-only sensitivity](S45-weight.csv) are earlier cross-checks. Never add the S45 delta to the complete S45 mass a second time.

| Estimate | kg | Meaning |
|---|---:|---|
| L22 | 4.751544 | 710 rows including the six common post fasteners |
| Retired | −0.547931 | Four posts and 64 original guard details |
| L23 kit | +0.451192 | 16 solids including eight radial screws valued at full geometric steel volume |
| New subtotal | **4.654805** | 658 rows at X14.332, Y−2.684, Z973.694 mm. First moment above Z300 is 3.135916 kg·m |
| Low / middle / high provision, head only | 5.067805 / **5.583805** / 6.469805 | Differentiated estimated hardware masses. No compatible brake yet |
| Remote drive and protection | 0.09 / 0.20 / 0.42 | Added at Z420, separately from the head. No purchase selection |

[Allowances](allowance.csv) bound the unweighed rotary connection, motor pigtails, sensor mounting, independent catch, mounting details, finish and heat rejection. These are engineering scenarios. There is no supplier weight for the chosen wiring build. If a compatible size 100 brake existed it would add another 0.810 kg before support. The 0.670 kg size 90 is also unqualified.

The 360 [S45 comparison cases](mix45/cases.csv) each have three treatments. The same band replaces only L22 and retains the existing 0.50 kg neck contingency. Geometry removes that contingency to show the optimistic floor. Schedule replaces it with the corresponding allowance and charges the remote drive separately. It moves one already-budgeted thermal unit from Z600 to Z906, with any excess charged. Wiring and safety reserves outside those dedicated elements still need reconciliation. The deck, four casters and proposed host are different scenarios. The rendered development assembly cannot be mounted on an assumed commercial host without a new interface.

| S45 middle, 500 g common comparison | Original contingency retained | Dedicated allowances |
|---|---|---|
| N40, parked on hypothetical commercial base | 112.537 kg, Z300.85 | 113.016 kg, Z302.79 |
| N40, 1,371.6 mm button posture | 112.537 kg, Z316.53 | 113.016 kg, Z318.41 |
| B60, parked on hypothetical commercial base | 113.895 kg, Z301.14 | 114.374 kg, Z303.06 |
| B60, same button posture | 113.895 kg, Z316.64 | 114.374 kg, Z318.50 |

The H5M11-R148V arithmetic uses the supplied 60 kg base, bare CG Z103 and recommended combined Z300. These mid cases miss 110 kg and the recommended height. No evidence establishes stopping or holding after loss of power. The illustrated OLD N40 unladen parked middle case with dedicated allowances is about 61.18 kg at Z465.05 and still lacks qualified running gear. Do not infer door, sill or elevator capability.

## Drive and retention decision

The mechanical load passes through the crown, inner race clamp, crossed roller bearing, housing and Y plate to the posts. The frameless motor carries torque, and the stationary collar carries its own cover loads. Neither the printed cover nor any drive or anti-rotation tab provides independent crown capture. The six fixed bench spacers bypass the motor altogether. A verified independent support and a separately rated arrest path are mandatory even when parked.

* [IKO CRBS808VUU](https://ikont.com/api/directus-asset/0cd50e6b-5a8a-40ef-921b-21b50ae63abc?modified_on=1796152446187#page=14), Ø80 × 96 × 8 mm, 122 g, C₀ 15.50 kN. The inherited [static screen](L22-bearing.csv) gives a 3.992 factor using the [IKO method](https://www.ikont.co.jp/global_data/download/pdf_catalog/cat57151.pdf), 3.8 kg rotating limit, Z1086.5, simultaneous 4.5 g horizontal on each axis, 5.5 g vertical, X and Y ±50 mm and a further factor of three on equivalent load. Factor 3.380 at Z1130. The fixture reaction, bearing preloads, support stiffness, 0.38 mm clamp rim, thermal growth and fit remain unresolved. Check **real moving mass** separately. This bound assigns all motor and bearing weight to the rotating side plus 605 g of uncertainty for the inertia challenge. A heavier rotating brake or attachment invalidates that bound.
* [Kollmorgen TBM2G09413A](https://www.kollmorgen.com/sites/default/files/2025-12/TBM2G-KM_SG_00396_RevB_EN.pdf#page=40) is a 510 g estimate on Ø94.04 × 24.19 mm. The 1.56 N·m continuous 85 °C catalog point misses 1.65 N·m. The 155 °C point and 5.06 N·m peak cannot qualify thermal duty, impact or a passive hold. Its rated fixture includes a substantial heat spreader. The model's 3.42 mm sleeve is different.
* [Mayr catalog p. 8](https://mayr.com.sg/wp-content/uploads/2025/03/p_898000_v06_en_05_10_2023.pdf#page=8) and [operating instructions §§5, 9](https://mayr.com.sg/wp-content/uploads/2025/03/b.8981_Cobot.en_.pdf#page=17) support a spring-applied holding brake with a limited emergency-stop duty. Size 90 and 100 are nominally 6 and 9 N·m, dropping to 4.2 and 6.3 N·m at 120 °C. The independent adverse corner is 16.77 N·m of yaw reaction. A slipping brake does not axially retain the module. Do not assign the shock to a friction brake without a separate reaction and energy-absorption analysis.
* The [size 100 gauge trial](brake.py) inverts the rear-mounted 8981.29001 body, takes the stator plane to Z949.5, puts the rotor shoulder at Z932.85 and moves the motor 14 mm down. It represents Ø108 × 22.4, a Ø47 nominal opening, 1.5 mm pilot, 10 through stations on Ø54 and three M5 on Ø100. It uses an approximate split of the outer package, a provisional 5 mm shelf and gauge fasteners. Even then [10 positive intersections](brake-interference.csv) include 17,090 mm³ coil-bound overlap, 6,028 mm³ disc-bound overlap, the support, all three coil bolts and four lead exits. The rotor-disk fastener gauge is an envelope. The actual recesses, accessibility and vendor fastener rules remain unresolved. Reject this installation, including any assumption the coil can simply be machined smaller.
* Size 90 has a 3.44 mm radial driver shortfall against the actual spool. Size 100 nominal radial allowance in the unchanged Ø47 pilot aperture is only 0.06 mm. A replacement stack would need an f9 pilot, 16.65 ±0.20 mm split, K1/K2 checks, ≤0.08 mm axial runout, minimum wall tensile strength 300 MPa and checks on the magnetic keep-out, bolt preload and supplier screw assignment. Verify the depth limits and resolve the parts-list ambiguity before drawing approval. No joint is selected.

## EE45 replay

[Budget](budget.py) independently replays all 30 target-path phases of the supplied EE45 panel, 111 restarts at 30 s, 5,892 s moving yaw. The original warm grade deficit reproduces to 0.0001 Wh. Warm motor values use Kt 0.269 N·m/Arms, line resistance 0.67969 Ω and 87% drive efficiency. Use 1.5 I²R plus mechanical output and then the drive conversion. The 2 W electronics line remains in every case. The 42 V source uses 0.15 Ω plus 0.2 V drop. The 5.4 Arms screen belongs to this design review.

**Limited load sensitivity.** All 610 rotating IDs are unchanged. First moment about the vertical axis is 0.067881 kg·m. At 10° and 0.5 m/s², gravity plus inertial bias requests 0.149535 N·m. With 0.15 additional stationary bias that is 1.114 Arms and 1.453 W warm. Sum the maximum squared planar bounds of each rotating solid weighted by mass, add the whole motor and bearing at their outer radii and 605 g at R204. This gives a conservative geometry estimate 0.098571 kg·m² within that moving-mass case. A half-second ramp to 5 rpm requires another 0.1032 N·m. The [MOFLON ME2131](https://www.moflon.com/pdf/me2131.pdf) drawing lists 0.1 N·m plus 0.03 per six rings. Use 0.19 for three groups as an assumed moving allowance. Actual drag, seal preload, detents and external touch loads are unknown. Total 0.59276 N·m is a sensitivity, not permission to reduce the independent 1.65 N·m requirement.

| Warm target, no additional supply | Yaw power moving | Margin on N40 | 180 W arm coincidence |
|---|---:|---:|---:|
| EE45 original | 45.08 W | −63.92 Wh | 39.86 V |
| Free hold, same moving loss | 45.08 W | −54.44 Wh | 39.86 V |
| 0.593 N·m moving, grade hold | 6.05 W | +2.47 Wh | 40.025 V |
| 0.95 N·m moving, grade hold | 15.19 W | −13.02 Wh | See peak table |
| 0.593 N·m with size 90 | 6.05 W + coil | −5.24 Wh | 39.67 V boost |
| 0.593 N·m with size 100 | 6.05 W + coil | −8.04 Wh | 39.61 V boost |

The 24 V release requires 140 ms boost, then 8 V reduced holding voltage. At 120 starts the 71.6/8 and 83.4/9.3 W coils use 13.39 and 15.57 Wh respectively before conversion. The [180 W peak cases](peak.csv) exceed EE45's remaining 24 V allowance by 53.37 or 65.17 W on pull-in. Any future release needs a proven independent feed, energy handling, hot/cold timing and current monitoring. The [mission](mission.csv) distributes boost time across moving phases. It cannot prove the instantaneous bus dynamics. The slow, unbraked case is within 0.025 V of cutoff. Just 2.47 Wh across 7.82 h is not a useful margin. Stress produces −494.64 Wh. A separate 5 V store leaves +268.28 Wh and +19.44 Wh warm but −205.75 Wh and −0.18 Wh in stress. No proposed supply is approved.

[Winding-only sensitivity](temperature.csv) uses EE45's 25 °C/1.84 K/W and 40 °C/3 K/W cases with 60, 300 and 1,200 s illustrative time constants and copper feedback. The original request reaches 98.64 °C in the cooler case. Limited motion reaches 32.59 °C nominal and 58.47 °C adverse for the motor alone. The brake, electronics, accessible parts, antenna drive and eye are additional heat sources. Never use these estimates as a touch rating.

## Gates for an independent test team

1. Measure inertia, CG, bearing preload, rotor alignment, breakaway drag and shock reactions. Measure actual clamp stress, usable fits, single-fastener faults and overspeed stop energy. No retention credit until two mechanically suitable reaction paths are verified. A near-zero friction holding solution cannot secure an unpowered vertical assembly.
2. Qualify loss of encoder, limit wiring, watchdog, phase fault, overcurrent and supply collapse against independent de-energization, measured release response and restrained recovery. Demonstrate no uncontrolled restart or drop, including common supply and fastener faults. No timed software selector is a safeguard.
3. The [rotary envelope](rotary.brep) reserves one shielded gigabit channel and nine 5 A contacts on ME2131-S09. The central leads stay with the rotor. Verify exact DC derating, mutual heating, AWG22 routing, isolation, inrush, fusing, rotor installation and bend limits per [installation guide](https://www.moflon.com/pdf/install.pdf). Keep microphone array and speaker stationary. Keep the short bounded camera, iris and antenna flex separate. Route high-speed data only via the rated Ethernet channel. Demand local shutter, a hardwired lit indication whenever the camera has power, independently verifiable microphone disconnect, default-off acquisition on link loss, consent and operator stop. Verify multiple turns both ways with heading recovery, live link error testing and timestamped measured head and eye angles before survey use.
4. The [2,883 headings](turns.csv) repeat an angle-invariant, rigid-body radial argument. The R204 upper bound and R209 body exclusion are checked separately. No physical motion is implied. [The eye screen](eye.csv) evaluates 593 eye-to-guard intersections across nine rigid gaze poses with zero hits. They do not prove image quality. Check bare-camera versus assembled grid and flat field at neutral and corners, LEDs off, low, animated and bright, under high and low ambient light. Measure clipping, contrast, colored flare, rolling-shutter bands, lamp temperature, shutter opacity and flex travel. Eye and antenna motion remain unqualified. Record nothing without consent. Independently qualify navigation, room attribution, doorway clearance and elevator behavior.
