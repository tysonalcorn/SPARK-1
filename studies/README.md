# SPARK-1 • Socially Perceptive All-Purpose Robot Kit

## R48 research decisions

**Digital studies only. S30 stays parked. No purchase, fabrication, assembly, battery exchange, charging, lift, motion, survey, or service release.** The root [BOM](../BOM.csv), procurement register, installed reference and main documentation are unchanged. All component costs here are comparison inputs. Do not combine alternative line items with each other or with that register.

Read the [independent decisions](r48/DECISIONS.md), [visual and service review](r48/VISUAL.md), [wheel checks](r48/DRIVE.md), [energy review](r48/ENERGY.md) and [offline source guide](r48/PUBLIC.md). This study is based on [main](https://github.com/tysonalcorn/SPARK-1/tree/111f0800b9665d278829ec153df25a1536158e7b). Earlier material is referenced from [R47](https://github.com/tysonalcorn/SPARK-1/tree/9107141694fb33ba82164342ea744df6e87f0ebb) at its exact revision. The research branches have independent histories from the same public parent.

![S44 with the L22 exterior and the preceding arm, common scale](s44/results/L22-pair.png)

**Height correction for G44.** The **1,219.2 mm (48 in)** dimension runs to the tip of the mast. The highest crown hardware reaches **1,141.35 mm**. The original G44 wording is preserved for audit. The S44 illustration uses the preceding arm and two tire models. [G44's separate projection](g44/results/G44.png) uses a different elbow and four wheel reservations. Neither shows a qualified rolling chassis.

| Study | What the digital evidence supports | Outstanding conflicts |
|---|---|---|
| [S44](s44/README.md) · [illustrated review](s44/S44-review.pdf) | Revised skin relief, finish regions, head interface and a proposed low battery bay. [Joint CAD](../hardware/head/h48/l22/joint.zip) and [finish CAD](../hardware/head/h48/l22/finish.zip) are shared byte for byte with L22. | Five of six cowl roll probes interfere. The rear tool sequence, cable loop, caster hardware, guard and optical checks remain open. The low bay occupies the commercial chassis envelope. |
| [L22](../hardware/head/h48/l22/README.md) | The 4.752 kg modeled head leaves 254 g for omitted hardware if the 3.5 kg reduction is to survive. | Bearing static factor drops from 3.992 at 3.8 kg to 2.758 at 5.5 kg. No direct-fit brake, independent arrest, thermal path, rotary retention or practical service fixture is established. |
| [G44](g44/README.md) | An 80 mm elbow fits the parked comparison. | The shoulder exceeds rating at 500 g level reach. The adverse 250 g case leaves 16.57 g extra tip mass. Only 8 mm of the tray item meets both pads. A 0.1° pitch error jams the USB sleeve. |
| [EE44](../hardware/electrical/ee44/README.md) | Earlier OEM accessory and energy sensitivity. | The 45.96 Wh margin depends on accessory power and low holding loads. Other cases fail. The raised pack conflicts with 57 retained bodies. |
| [EE45](../hardware/electrical/ee45/README.md) | Latest four-wheel comparison, 100.31 kg parked estimate. The sleeve moves 500 mm at nominal alignment. | Edge roll of 0.35° jams the sleeve. Stop loss threatens the charge guard. Converter and front plug conflicts persist. Motor envelopes reach the modeled 6.35 mm lip 34.42 mm before the tires. The adverse electrical case reaches 39.419 V against 40 V. |

## Mission boundary

A modeled eight-room outing takes 235.46 minutes and 552.80–858.99 Wh for the upper body. This is an energy comparison for the original 3–4 hour goal. The separate 469.38-minute, 24-room, three-floor survey exceeds 1,152 Wh dispatchable upper energy by 63.92–112.62 Wh warm and 727.08 Wh stressed. A separate drive budget would cap average draw at 73.63 W for the full route. Two operator-assisted 12-room legs leave just 37.99 Wh per stressed leg and fail with 65% usability. Shorter outings require safe shutdown, secured hardware, isolation and a qualified recharge or cold exchange. No hot swap.

The eventual benchmark is autonomous capture and coverage checking in authorized rooms, normal unlocked door and elevator passage, reporting missed areas and operator-approved export. Obstacle and person avoidance, stop performance, ordinary door closure and latching, elevator transitions, privacy and consent remain unqualified. No access bypass, emergency controls, wedging or obstruction of egress.

## Read the original evidence

Six immutable source packages are represented once per unique file. Some original links and relative inputs refer to the pre-deduplication layout. Use the [cross-reference list and restoration instructions](r48/PUBLIC.md) before replay. The frozen studies record their status at the time of review. Publication of research does not lift a hardware hold.

