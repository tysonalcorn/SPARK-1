# 48 V Hermes  |  independent alternative

**Keep the [SLAMTEC 48 V Hermes](https://www.slamtec.com/en/48v-hermes/spec) as a conditional comparison only.** No installed geometry or procurement entry changes. The manufacturer lists 465 × 545 × 357 mm excluding the controller, 60 kg base and 50 kg rated payload. The 80 kg flat-floor maximum is a different condition. Neither a verified moment limit nor the actual base center of gravity is available here. The Z300 model is a design sensitivity taken from the [Apollo guidance](https://www.slamtec.ai/wp-content/uploads/2024/06/AM201_SLAMTEC_Apollo_usermanual_A5M31_v1_en_0613.pdf#page=17). Do not attribute that rating to Hermes or assume a slope, braking or mounting allowance.

## Mass, interfaces and alternatives

[R46 and S43 comparison](results/hermes.csv) starts with 60 kg base, 4.362921 kg of partial arm geometry, 4.178477 kg adapter and post proxy, 2.918093 kg provisional panels and supports, and 10 kg at Z450 for the remainder. The G42 adapter only accounts for mass in this calculation. It is not a Hermes interface. The 10 kg is a placeholder covering unresolved costs in mass, including remaining arm and hand, physical restraint, controls, protection, tray, harness and service features. At 15 kg allocated the S43 N60 comparison already reaches 112.99 kg without a carried object. Do not add the 2.35 kg actuator-only set from the separate MP screen.

| Scenario with N60 at Z460 | Gross kg | Maximum bare Z for combined Z300 |
|---|---:|---:|
| R46 original neck | 106.565 | 64.51 mm |
| R46 hypothetical 3.5 kg removed at Z940, carrying 0.5 kg at Z930 | 103.565 | 96.59 mm |
| S43 full support estimate | 107.988 | 50.43 mm |
| S43 with 0.5 kg and no reduction | 108.488 | 45.18 mm |
| S43 with 0.5 kg and the same hypothetical reduction | 104.988 | **82.52 mm** |

About Z300, the high estimate sums group mass times the upper Z coordinate minus 300 mm, then divides by 1,000 for kg·m. The unladen base must offset that moment with 60 × (300 − base Z) / 1,000. The S43 ledger replaces only the original 730 head elements with the 736 contributing rows of [upper.csv](results/upper.csv). All positions are upper-bound proxies. Real distributed mass and a different mounting pattern can change these thresholds.

**A lighter bearing alone is insufficient.** With a hypothetical base Z100, N60 and 0.5 kg carried, S43 exceeds the comparison by 3.289 kg·m. The correction at Z940 would be 5.139 kg. Merely deleting both bridges, their hardware, the motor and its foot removes 3.978 kg but leaves the comparison 0.850 kg·m over even with no replacement. If the race and spinning hub also disappeared, a complete substitute at Z940 could weigh only 0.348 kg. The lower-energy N40 case allows 1.723 kg under this same aggressive comparison. These are [counterfactual limits](results/moment-target.csv) derived from [group contributions](results/upper-groups.csv), not proposals to remove safety hardware or leave the head unsupported. A genuine improvement needs a lighter complete mechanism, mass placed lower or a documented receiver with adequate load moment.

## Actual envelope challenge

[Collision counts](results/hermes-path.csv) reserve the rectangular footprint in both cardinal orientations against the same lower structure used in the paired illustration. Remove the original carriers and fixed pack. Retain the old frame to expose the scope of rework. A box 545 long along X reaches 120 frame, 67 shell and one tray body. Swapping the axes reaches 120 frame, 127 shell and one tray body. A conservative box intersection is not a detailed supplier collision. Detailed controller, mounting, tire and stopping envelopes are missing.

A low flat N60 (313 × 247 × 148) centered at Z460 has its bottom at Z386. Only 29 mm separates the case and the nominal top of the base before the unknown controller, support, harness, isolation and guard. With 3 mm expansion it hits 129 records including 42 tray, 10 shell, seven system and 70 structural bodies, rising to 143 on the +500 mm X sweep. Even a 240 × 160 comparison at a different higher berth failed in [the other layout](vehicle.md). A separate low N40 (300 × 171 × 144) hits 46 bodies before adding guards and 50 with 3 mm expansion. No service route clears. Receiver width between the proposed short posts is 230 mm. A separate 5 mm allowance per side would require 257 mm for N60. No relocation of the approved outer shape, tray or shoulder is implied.

## Separate power domains

R46's lower-loss payload scenario assumes 42 V open circuit, 0.150 Ω, 0.2 V fixed loss and 1 W local load. With moving capture, door overlap and 10 W added demand the mission needs 1,634.19 Wh with 40.69 V minimum. N60 has +93.81 Wh after reserve. This differs from the inherited +17.82 Wh and failed 38.25 V case. These are assumptions, not a selected regulator or battery. Two charged N40 starts can leave +48.58 Wh on the worst modeled leg across 534.21 minutes plus intervention. That option requires a safe attended shutdown and supported exchange. No hot swap or autonomous continuation is assumed. Reference pack-only $1,239.99 versus $1,679.98 for two N40 units excludes charger, protection, retention and shipping.

The Hermes base uses a separate 44.8 V × 29.4 Ah nameplate. With the 60% dispatch rule, 790.27 Wh over 469.38 minutes allows about 101.0 W average. The 62 W and 16 h catalog references alone do not prove the actual loaded route. Require the actual variant's native battery, stopping and service data, conditional payload, support polygon under a missing support, dynamic brake sharing, measured loaded base center and allowable pitch/roll/yaw moments before pursuing a receiver design. Verify a real low bay including guided independent support and retreat allowance. No supplier has been contacted.

