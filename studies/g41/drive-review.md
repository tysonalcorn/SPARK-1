# G41 mobility decision

**No candidate passes the independent stopping and threshold gate.** Keep the vehicle parked in the design. Do not spend mechanical detail on an unqualified powertrain. The four-contact study below is a new requirement screen and does not rely on earlier unrecovered CAD. No new mobile geometry or onboard BOM substitutions.

## Commercial alternatives

Approximate remaining masses use an illustrative 110 kg gross challenge, including the base, upper structure, any separate power pack and all accessories. This is an analysis point, not a new payload allowance. Bare length is compared with a 630 mm design envelope without assuming shell fit. The listed base includes its own supply, so compare a complete replacement ledger before adding or removing a pack.

| Candidate and primary evidence | Reported specifications | Constraint and next decision |
|---|---|---|
| [Woosh OSH60-DIFF-S Open Frame](https://www.wooshrobot.com/en/products/osh60-diff-s-open) | Ø524 × 339 mm, 60 kg base, 60 kg rated payload, 730 mm straight and turning aisle, 20 mm step and 20 mm gap separately | 50 kg to the gross challenge. First OEM data candidate if the upper assembly can be weighed and its CG held within approved limits. High deck displaces the existing low bay. Price and supported accessory power TBD. |
| [Woosh OSH100-DIFF-S Open Frame](https://www.wooshrobot.com/en/products/osh100-diff-s-open) | 617 × 480 × 246 mm, 75 kg base, 100 kg payload, two-wheel differential with swing-arm suspension, 780 mm straight and 980 mm U-turn aisle, 20 mm step and gap separately, grade under 5%, 42–54.7 V, 30 Ah | Only 35 kg to the challenge and 13 mm spare length before bumper, shell or service. Rated navigation up to 1.2 m/s says nothing about 60 mm/s continuous torque, asymmetric grip, braking or a changed CG. Quote only. |
| [MiR250](https://mobile-industrial-robots.com/products/robots/mir250/specifications) | 800 × 580 × 300 mm, 94 kg base, 250 kg payload, 20 mm gap, 1,450 mm corridor and 1,500 mm doorway in default configuration | 170 mm longer and only 16 kg to the challenge. Reject for this envelope. [Technical guide](https://download.astor.com.pl/dokumentacja/Mobile%20Industrial%20Robots/Roboty%20MIR/MiR250/Podr%C4%99czniki/mir250-technical-guide-10-en.pdf#page=40) discusses protective stopping and mechanical backup. It does not qualify a converted robot for an asymmetric brake loss. [Italian distributor](https://abrarobotics.com/prodotti/amr-mir250-base.html) indexed indicative package from €53,141 excluding VAT. Regional listing varies and includes services. No US landed quote. |

The Woosh product pages do not establish a wheel radius with wear, minimum friction, per-wheel reaction, stopped holding torque, dynamic brake energy, independent channel behavior, acceptable external moments, crawl thermal map or a safe one-wheel loss for this upper structure. An E-stop port alone cannot supply this evidence. An integrated platform requires a separate layout and electrical review, including preservation of sensing and protective fields. Do not mute fields to gain clearance.

### Building conditions

The [US Access Board elevator requirements](https://www.access-board.gov/ada/chapter/ch04/#4074-elevator-cars) distinguish platform gap and leveling tolerance. A 1¼ inch gap is 31.75 mm and a half-inch leveling challenge is 12.7 mm. A 20 mm gap specification cannot cover the former. The 6.35 mm step screen is a smaller route challenge. A geometric wheel sag of 1.411 mm over a 31.75 mm slot at 90 mm radius assumes two rigid edges, no leveling error, no tread compression and no smaller castors. It is not a crossing demonstration. Do not combine step and gap capacities, or infer that a particular elevator meets the limiting dimensions. Preserve protected stopping distances, sill and cliff sensing, side sweep, accessible exit and room attribution. No travel, elevator or door timing is added to an energy model here.

[Ordinary accessible doors](https://www.access-board.gov/ada/guides/chapter-4-entrances-doors-and-gates/) motivate a 22.2 N disturbance. Fire doors, exterior doors and actual latch forces require device-specific evidence. A stress case at 930 mm height and ±310 mm lateral offset tests external reaction only. There is no permission to move under load or to use egress hardware beyond normal authorized operation. An ordinary button task and any supervised cable insertion still require a separately restrained, stationary base. No driving while tethered.

## New architecture test

Four separately driven and independently braked contacts, front and rear on each side, can keep a side active after one brake fails. The screen assumes independent continuously variable wheel reactions during controlled stopping. That optimistic bound also tests whether a complete side outage could be tolerated. This is a comparison of force requirements, not a motor or controller rating. Fixed-wheel scrub in turns, suspension dynamics, bearing strength, regen and a common control fault can only add qualification work.

* Half wheelbase A = 0.200 m, half track b = 0.238 m, R = 90 or 100 mm in climb and 90 in descent. CG x = ±38 mm, y = 50 or 80 mm, height z = 500 or 600 mm. These are challenges, not measured limits. Mass points 76.90, 99.16 and 110 kg. A 3% minimum vertical load per contact is a screening reserve and does not establish a tip margin.
* With forward/rear contact coordinates a and c, u = (2x_eff − a − c)/(a − c). For front/rear i and left/right j equal to ±1, Nᵢⱼ = W(1 + iu + jy/b + ijk)/4. The diagonal perturbation k = ±0.05 preserves weight and first moments. The program asserts those balances. A real wheel may lift earlier. No claim for a single-wheel pothole, diagonal crossing or combined crossfall.
* At a square edge h use e = √(2Rh − h²), r = R − h. Ascending a = A + e, c = −A, x_eff = x − zh/(2A) − 0.055z. Torque comparison = 1.5(eN + rF) at a leading tire and demand μ = (eN + rF)/(rN − eF). Uniform 5.5% resistance shares F proportional to N. The adverse column instead challenges each leading tire with the entire drag and retains the worst independent result. It is not a simultaneous double application of drag. Load transfer is first order. [Two-wheel reference](results/two-reference.csv) retains a conservative R lever on drag. For a 60% axle at 110 kg and y = 50 mm it gives 29.77 N·m and μ 0.765 at 6.35, then 38.22 and 1.056 at 12.7.
* At downward edge entry, a = A − e. Effective deceleration a* = 0.30 m/s² + 2% gravity. x_eff = x + (ma*z + 0.93D)/W + zh/(2A). With total P = ma* + D, moment Y = Py ± 0.310D and side demand (P ± Y/b)/2. A front contact can provide longitudinal force between −eN/r free and N(μr − e)/(r + μe) at saturation. Rear contact uses e = 0. A failed brake coasts while its wheel remains loaded. Each side must independently fit its interval at the requested deceleration. A straight full lock is only an endpoint diagnostic, with no speed or deceleration control credit. A nonempty longitudinal interval alone is insufficient.

### Results for the smaller lateral offset

[Climb](results/four-climb.csv), 110 kg, 90 mm radius, μ ≤0.8. Passes are counts over the eight x, z and diagonal combinations.

| Rise | Distributed pass | Peak torque | Concentrated pass | Peak torque | Worst concentrated μ |
|---|---:|---:|---:|---:|---:|
| 6.35 mm | 8/8 | 18.28 N·m | 2/8 | 23.50 N·m | 1.64 |
| 12.7 mm | 8/8 | 23.07 N·m | 0/8 | 28.00 N·m | 3.53 |

[Controlled stopping](results/stop-summary.csv) over three masses with both fault sides and both disturbance signs where applicable. [Individual cases](results/four-stop.csv) retain negative results. Zero contact means the arm is not applying a force.

| Surface | External force | Intact | One front open | One rear open | Whole side lost |
|---|---:|---:|---:|---:|---:|
| Flat μ 0.35 | 0 | 24/24 | 48/48 | 48/48 | 0/48 |
| Flat μ 0.35 | 22.2 N | 48/48 | 82/96 | 96/96 | 0/96 |
| 6.35 mm down μ 0.35 | 0 | 12/24 | 0/48 | 0/48 | 0/48 |
| 6.35 mm down μ 0.8 | 0 | 24/24 | 24/48 | 48/48 | 0/48 |
| 12.7 mm down μ 0.8 | 0 | 21/24 | 0/48 | 42/48 | 0/48 |

### Power loss is a separate gate

Assume four equal spring brakes, one stuck open and the other three at independent ±15% torque endpoints. On a locally flat route at μ 0.35 with the 2% adverse grade allowance, three low brakes need at least 110a*R/(3 × 0.85) = **1.926 N·m nominal each**. At 76.9 kg, x = 38, y = 50, z = 600 mm and k = −0.05, the lightly loaded rear-right wheel imposes an upper bound of **1.589 N·m** when it remains active and all surviving brakes are high. Solve 1.15T/R ≤ μW(1 − x/A − 3 × 1.15Tz/(ARW) − y/b + k)/4. The [torque windows](results/passive-window.csv) do not overlap across the full mass range. At 80 mm offset even the 110 kg challenge has an upper bound of 1.752.

Of 768 [passive cases](results/passive.csv) at 50 mm, 741 meet the no-slip inequality, none has exactly zero uncompensated yaw moment and the unconstrained mismatch reaches 10.76 N·m. This does not predict a yaw angle or show that every nonzero error is hazardous. It identifies the missing transverse reaction, stiffness, measured transient and safe swept-space bound. Saturating cases need a different motion model. Fixed torque plus a larger motor cannot resolve the incompatible requirements.

### Reopen only with discriminating evidence

1. A manufacturer-supported combination of loaded CG box, step and gap envelope, leading wheel reactions, tire friction range, continuous crawl and thermal torque, brake type, holding/dynamic ratings, single-failure paths and hot/worn engagement delay. Require actual load, current and bus-voltage maps and confirmation of the auxiliary supply. No battery replacement is presumed.
2. A reviewed captive fixture with adjustable mass and measured corner loads, external redundant containment, a replaceable flat/split-friction surface and independent inertial/force logging. A future authorized program would compare wheel-end loss, mechanical path loss, complete side loss, low-voltage shutdown, torque dispersion, skid, rollback and steering. Predefine acceptable yaw excursion from real aisle and stop clearances. Never infer independent support from powered correction.
3. First bound level-floor low-speed performance. Test step, slot, diagonal sill, threshold stop and stationary external loading as separate future gates. Building trials require verified safe interruption, normal authorized passage and closure, and a separate safety review. Until those gates, retain the parked study only.
