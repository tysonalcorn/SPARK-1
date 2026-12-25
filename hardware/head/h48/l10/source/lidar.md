# Two stationary C1 scanners and one D455

**Parked review only.** Keep power and data physically isolated, cameras shuttered and microphones muted. No live testing, recording, motion, procurement or fabrication approval. Sources reviewed 2026-12-25 UTC.

## Bracket datums

Refer to [SLAMTEC C1M1 Fig. 4-1 p. 18](https://dfimg.dfrobot.com/95a9cd2bec674008b039ef43bcd5638e/wikien/cd3c18c5c4346ec9d52757a79b33444b.pdf#page=18), [Figs. 2-3 and 2-4 p. 11](https://dfimg.dfrobot.com/95a9cd2bec674008b039ef43bcd5638e/wikien/cd3c18c5c4346ec9d52757a79b33444b.pdf#page=11) and [current specifications](https://www.slamtec.com/en/c1/spec). Confirm exact revision before detailing. All distances below are mm.

| Reference | Each scanner |
|---|---|
| Axes | Place the origin where the rotating axis meets the mounting underside. In top view the OEM +X arrow points away from the lead, +Y right. Reported angles increase clockwise. For a body yaw positive counterclockwise viewed from above, subtract sensor azimuth from measured bracket heading. |
| Mount | Four M2.5 underside holes on a **43 × 43** square at all combinations of (±21.5, ±21.5). Eight stations for two scanners. Actual screw penetration **must not exceed 4**. Ignore case screws and side recesses for mounting. |
| Envelope | Rounded square **55.6 × 55.6** base, lower housing height 23.1, total height 41.3. The upper segment (18.2) and optical center height (29.8) are reference dimensions. General tolerance ±0.2. Reserve full 55.8 square and 41.5 height where corner radii and turret OD are unknown. |
| Exit | Fixed pigtail near the mounting plane centered on −X edge, nominal plan (−27.8, 0). Provide open radial relief between rear fasteners. No dimensioned gland projection, below-base clearance, wire length, bend radius or plug withdrawal. Keep restrained slack clear of the optical window and protect the gland during installation. |

Screen penetration as actual underhead length less intervening stack including washers, recess and compression. Example assumptions 6.0 ±0.2 length and 3.0 ±0.15 stack give 2.65–3.35 penetration. Prove minimum full engagement, bottom clearance, torque and retention separately. For centered pitches only, ±0.2 pitch variation contributes ±0.1 each side. Adding assumed ±0.10 bracket error per axis gives 0.283 maximum radial mismatch. A nominal Ø3.2 clearance bore around Ø2.5 leaves only 0.067 radial reserve before bore tolerance, datum error or skew. Require actual registration and tool-access evidence.

## Optical clearance

The published 0–1.5° scan field flatness describes one scan plane. No guaranteed vertical coverage or full beam envelope was found. For a sensitivity screen use h = 29.8 + δ ± r tan(1.5° + β) at horizontal radius r from axis. Include measured height offset δ and extra tilt bound β. Both signs are imposed challenges. At zero additional error this gives ±2.62 at r = 100 and ±13.09 at r = 500. Separately keep the full optical band clear in every required sector. Reserve h = 22.9–41.5 locally as a conservative exclusion, expanded for tilt and deflection. Check the entire aperture against guards, seams, wire loops and moving obstructions. Avoid unqualified glazing.

No accuracy credit below 50 mm. Neither azimuth overlap nor static rays prove low-obstacle or cliff detection. Future independently authorized target review must compare each scanner alone and paired, checking mutual illumination, dark surfaces, glass, occlusions, leg-height targets and loss of a scanner. Verify heading and time alignment independently per station. At 10 Hz and 0.15 m/s the body travels 15 mm in one revolution.

## Fixed wiring proposal

- [C1 interface pp. 11–14](https://dfimg.dfrobot.com/95a9cd2bec674008b039ef43bcd5638e/wikien/cd3c18c5c4346ec9d52757a79b33444b.pdf#page=12) calls the plug XH2.54-5P. Figure 2-5, wires above housing, shows left to right red VCC, yellow scanner TX, green scanner RX, black GND and a fifth position without an assigned function. Do not drive it or substitute a similar housing by name. Check delivered key, continuity and assignment. Each sensor uses its own 3.3 V TTL UART, 460800 baud 8N1, 46,080 bytes/s theoretical. TX feeds adapter RX and RX takes adapter TX. No shared UART, 5 V signaling or unpowered I/O drive.
- Retain one matched adapter per [DFRobot DFR1138 offer](https://www.dfrobot.com/product-2803.html). Each includes one C1, USB adapter and Type-C cable. Confirm C1M1 revision. Two installed kits at listed USD 69 each give USD 138. Count only one additional USD 69 against L9 BODY-BA10, outside the rotating head. If included USB leads do not qualify, [StarTech USB2AC50CM](https://media.startech.com/cms/pdfs/usb2ac50cm_datasheet.pdf) is a 0.5 m USB-A to USB-C data candidate per adapter, 22/30 AWG, USB 2.0. Verify bend, pull, hot resistance, adapter drop and EMI. Keep both separate from bridge-tied speaker and drive wiring.
- One [D455](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=142) remains on its own SuperSpeed port. Fig. 10-12 shows 124 × 29 × 26, two M4 rear mounts 95 apart with maximum insertion 4. Bottom USB-C center is 37.01 laterally and 4.06 longitudinally offset from the tripod axis, with two M2 retention points. Confirm orientation against actual unit. [Newnex U3S1A01C6D-010](https://newnex.com/usb-type-c-cables-legacy.php) is a 1 m A to angled dual screw C candidate. Check actual screw fit, [camera compatibility](https://newnex.com/realsense-3d-camera-connectivity.php), withdrawal, surplus restraint and USB 3 negotiation. Require independent physical power and signal isolation, actual-live indication and consent. No USB 2 fallback for the intended concurrent capture.
- Direct supply from [Pi 5](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html) fails the startup screen. Available shared USB budget is 0.6 A or 1.6 A with a detected 5 A supply. With 0.9 A camera allowance, two running C1s total 1.42 A before adapters and other peripherals. Starting just one alongside the other raises this to 1.96 A. Two starting together reach 2.50 A with the camera.
- Candidate only, [EXSYS EX-1185HMVS-2-PL](https://www.exsys.de/en/4-port-usb-3.2-gen-1-hub-board-with-15kv-esd-surge-protection/EX-1185HMVS-2-PL), EUR 83.25 incl. VAT observed. [Board sheet](https://www.exsys.it/wp-content/uploads/datenblatt_datasheet_ex-1185hmvs-2-pl.pdf#page=2) gives 113 × 61 × 19 and 51 g. Dedicated protected FU supply to 7–48 V terminal input, DIS self-power only, [USB3SAB3](https://media.startech.com/cms/pdfs/usb3sab3_datasheet.pdf) 3 ft USB-A to SuperSpeed B upstream. Reserve three of four A outputs. The 18 W aggregate and 900 mA per port limits do not establish USB 2 startup entitlement. A C1 leaves only 100 mA at typical start before adapter overhead, while the camera allocation leaves zero. Reject pending current, enumeration, isolation and reverse-power evidence. No hub, connectors or cable routes credited as installed.
- Require 4.8–5.2 V at each scanner, ≤150 mV ripple, with vendor recommendation above 5 V in normal operation. For a hypothetical 5.00 V source and 75 mV negative ripple allowance, 800 mA leaves only 0.156 Ω complete loop to the absolute floor before adapter losses. This does not meet the above-5 V recommendation. Verify worst-case under load and overshoot, or require independent regulated feeds and qualified isolated data adapters. No parallel VBUS or improvised power injection.

## EE33 cross-check

EE33 endurance33 protect.py and rotary.csv use a 9.94 A source screen and cold 15 W supervision plus 120 W controller initialization. Retire the previous 160 W startup study here. Keep optional loads absent through initialization. Require verified 85 W drive transition, valid 23–29.4 V raw supply, isolated arm and charge paths, fault latches and independent stop. Sensor power belongs to stationary FU. Preserve physically absent head feed and disconnected Ethernet. EE33 keeps the 3.24–3.96 A and 71.1–86.9 W rotary study bands. These are design windows only.

The 116 W upper reference already reserves 25 W bus-side main compute, 15 W supervision, one 1.3 W scanner and one assumed 4.5 W camera at 85% conversion. The [D455 table 7-9](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=105) gives 3.46147 W component power at the stated maximum mode, without bounding cold startup. Preserve the larger reservation. C1 at 5 V and 10 Hz has 230 mA typical, 260 mA maximum running and **800 mA typical startup**, with no published maximum start current here.

Calculate unused bus watts as 116 − 25 − 15 − head input − (4.5 + scanner pair watts)/0.85. At 23 V and 85% head conversion use the following EE33 inputs. Pair demand is 2.60 W running, 5.30 W with one starting and 8.00 W both starting.

| Head case | Head W | Run spare W | One start W | Two starts W |
|---|---:|---:|---:|---:|
| Two stages, expression | 43.726 | 23.922 | 20.745 | 17.569 |
| Two stages, bounded | 60.480 | 7.167 | 3.990 | 0.814 |
| Two stages, +10% | 66.759 | 0.888 | −2.289 | −5.465 |
| Two stages plus 0.10 Ω, bounded | 61.238 | 6.409 | 3.232 | 0.056 |
| Two stages plus 0.10 Ω, +10% | 67.692 | −0.045 | −3.222 | −6.398 |

The remaining watts still owe hub overhead, adapters, fixed yaw, audio, safety sensors, cooling, wire losses and reserve. Even nominal expression does not authorize operation. Require independent measured branch and total limits, one-at-a-time startup with the head off, positive acknowledgment before load admission and no automatic restart. If simultaneous coverage cannot fit, reject operation. Never disable a required scanner to recover budget.
