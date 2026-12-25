# G37 wheel decision

**Freeze one 48 V, 70% driven-load fixture hypothesis for independent review.** Keep the carrier, measured speed map, electrical interface, independent wheel retention, wheel-side brake, dynamic balance and site release on hold. No controller programming or physical work.

## Sourced comparison

The [eWheel S family, PDF p. 7](https://b-drives.com/wp-content/uploads/eWheel_family_2025.pdf#page=7) lists the 140 × 44 mm GA-05 with i30 gearing (7,360/247), 34 N·m nominal, 103 N·m peak and 90 N·m mechanical braking. Catalog GA-05 load class 500 kg does not establish combined impact, direction, bearing life or actual load sharing on this vehicle. Require tread and crown specification, static and dynamic force/moment envelope, IP00 guarding, cooling, feedback, connector tail and approved fasteners for the ordered configuration. Never infer low-speed duty or a minimum guaranteed brake torque from those entries.

| Mutually exclusive winding | Rated current | Kt | Family power | Listed travel speed | Ideal Kt × rated current × ratio | 85% sensitivity, capped at 34 |
|---|---:|---:|---:|---:|---:|---:|
| 24 V | 10.2 Arms | 0.099 N·m/Arms | 260 W | 0.5 m/s | 30.09 N·m | 25.58 N·m |
| 48 V | 7.6 Arms | 0.167 N·m/Arms | 400 W | 0.6 m/s | 37.82 N·m | 32.15 N·m |

Resolve the 24 V torque inconsistency, operating points and RMS current convention with a matched manufacturer curve before selection. The 48 V option avoids sizing around the old 85 W regulated branch. It requires an appropriate 48 V architecture. The N20 terminal 10 A comparison, 42 V open circuit and 350 mΩ path are conditional. A fixed N40 proposal needs a **separate** thermal and current model.

[Controller table](https://b-drives.com/en/drive-controller/) reference 111111111-0 corresponds to E-2D-F3 with 2 × 21 Arms nominal, 2 × 42 peak, CANopen, two 5 V RS422 encoder inputs, 9–60 V motor and 18–30 V logic supply. The [family controller page](https://b-drives.com/wp-content/uploads/eWheel_family_2025.pdf#page=12) covers higher peak variants. Do not apply their rating here. The 212 × 102 plan, 162 × 92 mounting pattern and four Ø4.5 holes leave case depth, connectors, heat paths and panel installation unresolved. At 54.6 V full charge only 5.4 V separates nominal full voltage from 60 V. Block regeneration into an unavailable pack, verify clamp, dumping, independent interruption, brake coils and emergency dissipation with the actual devices. STO removes drive torque. It neither holds the wheel nor proves the complete safety chain. Price, final order code, mass and stock of the matched pair remain unknown.

## Mechanical interfaces

[Original yoke model](results/adapter.zip) and [wheel state](results/wheel-items.csv) put axes at X−8, Y±238, Z70. Seven spacings were checked. At ±238 the [parked tire](results/wheel-gauges.csv) gauge is 8.84 mm from the caster sweep, ports reserve 8 mm from the rear skin and the yoke just **1 mm** from that skin. These are nominal parked distances. Recheck tire growth, paint, tolerance, side loading, runout, actual vent-down orientation and rear cable bend. Don't tighten the yoke against a cosmetic panel.

The proposed sequence presents each wheel to the loose 10 mm yoke at a bench before installing the unit on the unskinned portal. Five M6 × 20 gauges per wheel on Ø104 at 72° provide nominal 10 mm entry against 12 mm maximum. The Ø92.1 ±0.1 register can lose all diametral clearance before actual pilot tolerance. The Ø6.6 holes leave just 2.65 mm nominal material to the register. Retain four S35 M10 portal sites per side, with X−45/+29 and Z166/192. [58 staged checks](results/wheel-staging.csv) include driver, screw and assembly comparisons. Portal tools were checked against the selected bare module group only. No blind service, external cables or complete installation path is qualified.

The [bolt comparison](results/mount.csv) uses ideal bolt sharing, a point force at the floor, 1.5× vertical load and roll eccentricities of 37 and 109 mm. At 26.67 N·m the chassis group sees up to 1.95 kN nominal tension and 656 N shear per site. At 103 N·m the upper comparison is approximately 2.76 kN and 2.10 kN, with 14 kN preload per bolt required by a simplistic 0.15 friction screen. Positive load transfer, actual alloy contact, pilot bearing, prying, local T-slot and screw engagement, proof and fatigue remain unverified. These figures are not tightening instructions. Leave the earlier rejected heel, split-carrier load path and screw fit excluded.

## Capture the adverse wheel, especially when the casters carry little roll moment

[2,592 comparisons](results/steps.csv) span two mass ledgers, three net mass sensitivities, three axle shares and three lip heights. The upper 50 mm offset is used for all S35 cases. The EE35 N20 model carries the 120 mm offset sensitivity on incremental equipment. Added 0, 4 or 8 kg is an unknown **net** change. Never stack all earlier motors, brake and driver allowances onto a new bill. The [summary](results/drive.csv) combines vertical step lever, 5.5% drag, a 1.5 factor, and both proportional and one-tire drag. At 70% driven fraction, 6.35 mm lip and +8 kg, N20 reaches 21.73 N·m shared or **23.96 N·m** adverse. The 48 V proxy clears all 48 at that point. At 90% with +8 kg the 24 V adverse demand reaches 27.33 N·m against 25.58. The old 16 N·m maxon candidate remains rejected for this load.

The electrical sensitivity uses mechanical output divided by assumed gear and inverter efficiencies, plus three times effective hot phase resistance times the sum of squared phase currents. The 0.20 Ω value and 85% gearbox are examples. Actual RMS phase current, DC draw, gear and inverter losses, brake release, quiescent and thermal inputs require independent data. The legacy energy scenarios retain their separate high rolling budgets. At 100.38 kg the N20 roll comparison is already 132.62 W. The 66.58 W edge estimate using the assumed resistance cannot justify lowering that budget.

Use [fixed-pack fixture targets](results/fixture70.csv) and the [adverse transfer case](results/roll-transfer.csv) together. S36's 2,233 registered bounds contain all 20 exact wheel replacements. Absolute masses 80, 90, 100 and 110 kg are fixture test points. They do not predict finished mass. At 70% driven weight, model the caster contribution from proportional roll share down to none. With no caster roll credit, reactions are W × (0.70 ± |Y|/238) / 2. Use the light tire for single-line grip and the heavy tire for torque. The comparison combines μ0.35, 2% grade, 0.30 m/s² and an unexpected 22.2 N opposing force. The force is a challenge only.

| Offset, all roll moment at drive | Single surviving light tire | Heavy wheel, 110 kg and 6.35 mm lip | Light wheel with all drag |
|---|---|---:|---:|
| 80 mm | All four fail, −11.93 to −8.08 N | 30.65 N·m | μ0.882 |
| 50 mm | All four positive longitudinally, +5.37 to +15.71 N | 27.68 N·m | μ0.760 |

The analytic zero-margin boundary at the smallest mass is 59.31 mm. **|Y| ≤50 mm is a test hypothesis only.** Verify corner reactions, held-arm offset, battery exchange and variation in normal force over a lip. At 50 mm, the worst residual yaw demand still rises to **28.99 N·m**. [Earlier N20 one-line study](results/arrest.csv) peaks at 27.37 N·m. The calculations grant no capacity to a brake upstream of a shaft, coupling or gear failure. Abruptly applying 90 N·m would exceed the modeled friction moment. Require independently coupled wheel-side restraint, guarding, matched application ramps and a demonstrated safe path for differential faults. Unknown attachment, heat, mass and release power block selection.

### Evidence required before changing status

1. Obtain manufacturer approval for the paired wheel, orientation, output support, cable, ratio, brake order code, controller and current units. Require repeated hot torque-speed curves around 169, 244 and 268 motor rpm, both directions. Include low voltage, continuous crawl and thermal transients.
2. Propose a contained, externally restrained instrumented roller and edge fixture with independently measured tire forces, axle torque, yaw reaction, temperature, DC voltage and input current. Challenge 0, 3 and 6.35 mm lips in both directions, plus actual measured sill gaps and level mismatch. Include worst grip, caster yaw, one-wheel contact and complete loss of a drive line. Rising and descending are separate tests. Never extrapolate a vertical lip calculation to an elevator sill or stairs.
3. Require a separate loss-of-coupling retention path and a complete stopping-distance, yaw and tip budget with no operator intervention credit. Check the stopping reserve against cliff, bumper and survey blind zones. Defer all physical trials.

## Doors, elevator and time

The cargo tray remains in the body projection. The [sampled passage](results/door.csv) and [continuous parked yaw bound](results/passage.csv) both use 630 mm length including the rear scanner. For the 900 mm opening with an 88° leaf, a 17.26 mm additional lateral shift to Y−35.41 balances the two sides across ±2° yaw. It leaves 13.38 mm beyond the 50 mm allowance. A 10 mm position error leaves 3.38 mm and 15 mm consumes the margin. At ±5° the optimized spare is only 1.68 mm before position errors. The parked turning radius bound is 488.15 mm about the wheel midpoint. No moving-door clearance follows.

The [time comparison](results/circulation.csv) uses the EE35 itinerary once. At 60 mm/s the crossing reservation is 42.351 s and the straight elevator entry or exit is 12.167 s. The leg budget includes scheduled travel. Add only uncovered movement. Under the 46 V no-scrub sensitivity the regular two-start minimum changes from +50.47 Wh to −76.63 Wh if every crossing is additional. It does not establish endurance for the new drive.

A stationary arm still lacks lateral travel for the representative unlocked lever, 102.325 mm needed against 38 mm, with the tray obstruction still near 6.508° and a second obstruction at 9.642° even without it. Keep the tray. Do not move while applying arm force. Preserve independent restraint, unobstructed egress, ordinary closer and latch return. Use isolated mock controls for future button reach, force, release and stow validation. No bypass, wedging, emergency or firefighter controls. Report inaccessible rooms, protect bystanders and permit export only with explicit authorization.
