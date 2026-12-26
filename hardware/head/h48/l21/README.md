# SPARK-1 · L21 head and upper interface

**Digital review only. Keep the vehicle parked and the head unpowered.** This study removes the two transverse bridges, the two underside clamping shoes and the separate collar seats. Two S43 longitudinal rails receive the neck plate directly. The revised motor seat and shaft give the wiring its own path. An independent tabletop study uses a fixed optical grid without a quick-release coupling.

![Integrated S43 upper interface and three lower fastener groups](SPARK-1-L21-body.png)

The [1,962-body assembly](integration.zip) uses the actual S43 coexistence model, with its arm stowed, its tray retained and its original lower chassis. Its mast reaches Z 1,219.2 mm including the antenna. This is a comparison of head fit at that datum. No alternative mobile base sits inside this model. [G43](G43.csv) found 157 Apollo body obstructions, 12 intrusions into the lidar band and 248 Hermes obstructions with the legacy carriers and battery removed. No one of these chassis is selected.

## What is lighter

| Scope | kg | Boundary |
|---|---:|---|
| L20 comparison | 8.5053 | Includes shoes and yokes. Excludes lower receiver and dock. |
| S43 paired comparison | 9.9283 | L20 with 14 yoke items removed, S43 rails, bridges, their fasteners and six post screws included. |
| L21 [head.zip](head.zip) | 7.1468 | 715 solids including both rails at 0.8322 kg combined. Retains the L20 crown mass budget despite enlarging one internal hole. |
| L21 at same S43 boundary | 7.1695 | Adds 22.77 g for six post screws already present on the body. 2.7587 kg lighter, or 27.8%. |
| L21 with motor leads | 7.2325 | Adds 0.5 m at 126 g/m. This is the lower comparison used in the mobile budgets. |
| Rotating subtotal | 2.8908 | Includes the 208 g motor rotor and the rotary driver. Excludes moving bearing share, slip ring, cable and unresolved retention. |
| Isolated eye and crown | 2.1250 | Included in the upper. No neck, mobile base, audio chassis or bench tooling added to this line. |

Use [mass.csv](mass.csv), [upper.csv](upper.csv) and [map.csv](map.csv) for the detailed boundaries. The 589 unchanged upper bodies include the 56 iris LEDs, moving pupil camera optics, privacy hardware, eye mechanism and flexible antenna. The shell, eye axis, antenna and crown perimeter remain unchanged. The independent eye travel goal remains ±10°. Neck pitch stays fixed. No new gaze, mast or body motion has been qualified. The fixed microphone and speaker arrangement stays with the body. A digital fit does not verify a load path.

## Effect on the vehicle

The [G43 occurrence ledger](installed.csv) includes its plate, posts, skin and frame proxy and **2.350 kg** of three bare arm drives. Replace the old neck entry once. [Limits](limits.csv) and [balance](balance.csv) show the 63 g lead line alone, and separately 0.5 and 1.0 kg extra mass sensitivities at Z950. The extra cases are arithmetic sensitivities. The missing rotary leads, ring, encoder, brake, retention, shrouds, control gear and attachments still require actual masses.

* The MP400/N60 comparison at 110 kg leaves **6.721 kg** after the revised known parts. Substituting the S43 5.938 kg arm sensitivity for the three bare drives leaves **3.133 kg**. The initial R46 comparison left about 5.45 kg after bare drives. All are partial.
* Apollo/N60 leaves 36.484 kg by gross mass, yet the 300 mm whole-vehicle CG screen is adverse. At a 277 mm deck the modeled assembly spans Z296.16–307.25 for its combined CG. The high case exceeds the moment budget by 0.533 kg·m. At 317 mm deck even the low bound fails. The high bound fails by 1.332 kg·m. Negative additional mass columns indicate a deficit. At the high 277 mm bound, restoring zero margin from the neck alone would require about 0.80 kg removed near Z965 before any remaining load. A high-capacity carrier therefore requires its own CG, stability, sensor and braking review.
* The [SLAMTEC reference](https://www.slamtec.com/cn/apollo2/spec) and [manual](https://www.slamtec.ai/wp-content/uploads/2024/06/AM201_SLAMTEC_Apollo_usermanual_A5M31_v1_en_0613.pdf) apply to the OEM platform. No slope, combined load, accessible stopping or floor-transition capability is inferred. No counterweight has been added.

## R46 low-bay challenge

The [trade ledger](trade.csv) uses a larger partial arm allowance, 4.363 kg. The [Hermes substitution](hermes.csv) replaces only its 8.505 kg L20 line with the 7.233 kg L21 assembly including leads and post screws. The result saves **1.273 kg** from that baseline. A 3.500 kg reduction would require 5.005 kg, leaving a 2.227 kg gap before unresolved hardware.

The unchanged upper, the two rails with six post screws, the IKO bearing, motor and leads, the fixed guard and four stays alone total **5.496 kg**. Even removing the entire base, spindle, housing, rotary driver, cap and remaining drive fasteners could not reach the mass target. Those components provide necessary structure. Smaller bearings and smaller motors fail one or more of the load and thermal challenges. A real further reduction requires a different rated support and actuator or a lighter upper assembly with its own load and retention evidence. No weight credit is granted to eliminating the drive.

In the [48 V Hermes](https://www.slamtec.com/en/48v-hermes/spec) comparison, keep the R46 assumption of 10 kg open hardware at Z450 and the N60 pack at Z460. Assign Z950 to the motor leads and use upper Z bounds for the head and post screws. The base CG is unknown. The 300 mm comparison is an imposed design screen.

| At assumed Z100 bare base | Gross kg | High combined Z, mm | Base Z ceiling for 300, mm | More reduction needed at Z940 |
|---|---:|---:|---:|---:|
| Empty tray | 105.292 | 312.09 | 78.78 | 1.990 kg |
| 500 g at Z930 | 105.792 | 315.01 | 73.53 | 2.482 kg |
| 500 g and 15 kg open hardware | 110.792 | 321.11 | 61.03 | 3.654 kg |

The high carried case with 10 kg of open hardware exceeds the comparison by 1.588 kg·m at Z100 even though it leaves 4.208 kg to 110 kg. These are mass sensitivities. They do not transfer the electrical endurance comparison to a revised build. The mount moment, dynamic arrest, protective fields, actual pack location and motor losses all remain unresolved. Keep the platform unselected.

## Decision

Advance the **direct bolted tabletop layout for independent static review**. It avoids a suspended head transfer and keeps neck service out of the home procedure. Retain the lighter S43 interface for engineering comparison only. The drive, retention, electrical safety, arm movement, service handling and supporting structure remain open.

* [Mechanical and electrical evidence](ENGINEERING.md)
* [Assembly dependency, tabletop and qualification plan](SERVICE.md)
* [Incremental cost references](delta.csv)
* [Reproduction and input provenance](REPLAY.md)

No procurement, fabrication, live testing, capture, operation, publication or change to the canonical BOM is authorized by this package.
