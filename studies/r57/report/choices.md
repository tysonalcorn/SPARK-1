# What to keep at the existing width

## Traction and independent stopping

Use S52-Q as a load and access model only. The [b-drives family table, PDF page 7](https://b-drives.com/wp-content/uploads/eWheel_family_2025.pdf#page=7) places the 48 V Ø140 mm eWheel S at reduction 7360/247 in the GA-05 group. Each lists 34 N·m nominal, 7.6 Arms, 400 W and 90 N·m mechanical braking. This is a different motor from the 754 W X retained in the earlier electrical list. At 0.65 assumed efficiency, the torque constant gives 24.58 N·m at nominal current. Use that lower conditional limit. The [controller data sheet](https://technosoftmotion.com/wp-content/uploads/P025.027.E201.DSH_.10G.pdf) requires external cooling for rated current and separate low-voltage supplies. Neither four times nameplate power nor phase current is battery draw. A torque-off input supplies no load-side holding torque.

[grip.py](grip.py) independently eliminates each side's force sum and the total front reaction, then clips the admissible front-force polygon. It checks two poses, five center offsets, three twist values and six approach phases. The four-drive solution needs at most 16.52 N·m in solved conservative cases at μ = 0.60. Added torque cannot cure the unsolved cases. Three contacts at the same stress loads and friction solve only 20/40 before the nominal current screen, including one 5 kg drive allowance that might ultimately be replaced by steering and retention. Treat them as force sensitivities. No three-drive installation exists.

| Contact model | Feasible at ±5% diagonal load transfer | Grip for every case | Largest equal and opposite corner transfer at μ = 0.60 |
|---|---:|---:|---:|
| Additive equivalent 8.174 mm step | 156/180 | 0.696 | 6.44 N at parked weight |
| Both sharp corners touched by a rigid disk, effective 6.395 mm | 178/180 | 0.616 | 44.43 N at parked weight |

The second depth changes the climb angle only. Neither model measures tire deformation, skew or suspension. At ±5°, G54 already predicts roller interference in the oblique crossing. Use the two limits to design a future isolated load-distribution test. Measure loaded radii, corner forces, compliance, roller gaps and floor friction on both entry and exit. A pure vertical climb claim does not cover a compound transition.

[trade.py](trade.py) solves available braking per side at zero yaw. At 0.60 uniform grip the weakest diagonal permits 0.0733 g in the G54 matrix, dropping to 0.0481 g at 0.35. At 0.10 g only 50/60 diagonal cases remain feasible on 0.60. A full skid on a high-grip floor can unload the rear at 0.410 g in the adverse geometry. Analyze controlled diagonal braking separately from loss of power and a locked reducer. A jam can produce excessive force and yaw. Require measured interruption latency, independent energy absorption, slip and tip margin with a seized wheel, a failed control side and adverse loading before any powered proposal.

A six-contact hub alternative starts at 108.534 kg on the older S51 ledger, or 108.142 kg with just the support accounting change. The [MPW140H-900V48-E](https://electrocraft.com/products/wheel-drives/mpw140-h/) pair needs about 96 W copper loss at 9 N·m each from the published motor constant. Heat sinks, restraints and controls remain open. Raising the modeled rear limit from 9 to 24 N·m changes none of the 17/108 complete scores at 0.60. The [commercial scores](../S52/studies/s52/commercial/route_score.csv), S52 paired-side cases and G54 per-phase cases have different denominators.

## Commercial fallback

Use a 2 kg receiver allowance and both protected packs. [Retirements](../G54/studies/g54/results/retirement.csv) and a deliberately optimistic height model remove the earlier running gear once. These comparisons omit necessary adapter redesigns, thermal provisions and service validation.

| Product | Gross / remaining rated payload | Decisive issue |
|---|---:|---|
| [Apollo 2.0](https://www.slamtec.com/en/apollo2/spec) | 118.69 / 1.31 kg | The [manufacturer manual, p.15](https://bucket-download.slamtec.com/45c92a58554ff2fffcac99db9a7af9e099483d0a/AM201_SLAMTEC_Apollo2.0_usermanual_A5M31_v1_cn_0613.pdf#page=15) gives 100 mm chassis CG and recommends at most 300 mm combined. The model gives 325.52 mm. Recovering 3.03 kg·m means lowering the entire upper CG 38.49 mm. Removing only the low drive pack worsens the result to 327.38 mm. |
| [Ranger Air](https://global.agilex.ai/products/ranger-air-embodied-ai-humanoid-mobile-platform) | 131.69 / 1.31 kg | A 2.5 h loaded catalog runtime falls short of the three-hour target. A nearer payload rating alone does not establish CG, combined step and gap traversal, or passive arrest. |
| [Poseidon standard](https://www.slamtec.com/en/poseidon/spec) | 158.69 / 71.31 kg | Its rated 150 kg payload eases the cargo constraint at a large mass cost. Its 40 mm step and gap figures are separate. Brake selection and the load-specific stopping path remain open. |

**Poseidon datum correction.** G54 used 320 mm overall height as the receiver datum. The manufacturer specifies a 236 mm mounting deck on the standard platform. Correcting just the 2 kg receiver reduces the upper CG by 2.14 mm or the combined moment by 0.168 kg·m. The filled 236 mm comparison still overlaps each foam reservation by 387,688 mm³ and both floors. See [deck.txt](deck.txt). This is a solid bounding prism, so obtain the real platform outline before declaring a physical clash. No commercial base qualifies as a direct exchange.

[OpenELAB](https://openelab.com/products/agilex-ranger-air-embodied-ai-mobile-platform) lists Ranger Air at $4,935.60 with sold-out indications. [AIFITLAB](https://aifitlab.com/products/slamtec-apollo-2-0-robot-platform) lists Apollo at $7,500 backordered. These are alternative USD listings checked 2026-12-26, without shipment, tax or integration. They cannot establish savings against the unpriced four-drive architecture.

