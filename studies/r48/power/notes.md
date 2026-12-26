# R48 · EE44 with L22

**Keep power, charging, motion and procurement on hold.** The numerical work reproduces. The actual head balance and simultaneous load leave no robust reserve.

Run `python3 -B power/check.py` from the review root with the two frozen ZIPs in `inputs/`. Standard library only. The replay verifies both archive hashes, the three provisional L22 tables cited by EE44 and the shared yaw table. It independently combines the 25 phase durations, guarded yaw seconds and rail allocations. The 108 yaw rows and 24 simultaneous cases agree within 0.00001 in the checked quantities. These are model inputs and simulations. Neither power source was tested.

## Separate energy budgets

The 469.38 min full scan and interaction schedule budgets 1,152 Wh for the payload and 790.27 Wh for the base after 75% usability and 20% reserve. With a split processor supply and no stationary yaw torque, payload headroom is 45.96 Wh. It becomes −30.46 Wh at 3 A stationary, −54.74 Wh without processor offload at zero hold, or −453.76 Wh in the separate adverse schedule. The base uses 643.00 Wh stressed plus 110.30 Wh for processor and storage, leaving 36.97 Wh. Any extra intermediate conversion must exceed 74.90% efficiency just to break even. At 85% only 17.51 Wh remains. Keep both sources independent.

With 5,892 s moving yaw, the following sensitivities assume the same stationary torque for every remaining second at 10° inclination, 0.5 m/s² lateral acceleration and 0.15 N·m extra. These are margin probes, never permissions for slopes, powered holding or safe stopping.

| EE44 motor case | Holding ceiling | Current L22 0.2995 N·m | 3.8 kg at 70.711 mm radius | 3.8 kg at 10 mm radius |
|---|---:|---:|---:|---:|
| 1 · 85 °C | 2.327 A | 1.114 A, +35.45 Wh | −18.62 Wh | +39.56 Wh |
| 2 · 85 °C, adverse winding and drive | 1.162 A | 1.237 A, −1.72 Wh | −76.90 Wh | +4.00 Wh |
| 3 · 155 °C, adverse winding and drive | infeasible even at zero | 1.237 A, −31.26 Wh | −123.21 Wh | −24.27 Wh |

The advertised 2.327 A intersection applies only to case 1. Case 2 requires less than 0.28134 N·m sustained or documented relief from that duty. Even the 10 mm balance target then leaves just 0.51 W average for omissions. Prioritize mechanical balance and independent passive restraint, followed by actual hot friction, winding, driver, stopping and measured duty data.

## Voltage and source checks

At 42 V open circuit, 0.2 V fixed drop and 0.15 Ω total, the 40 V floor permits 480 W at the converters. The simultaneous case 1 demand of 551.97 W draws 13.90 A and falls to 39.715 V. It would require 42.270 V open circuit or at most 0.13044 Ω at 42 V. Only 180.99, 163.77 or 150.13 W arm load fits in cases 1–3 versus 240 W requested. Specify hardware-enforced concurrency limits with measured source impedance, transient headroom and safe cutoff before crediting this model.

- [SLAMTEC](https://www.slamtec.com/en/48v-hermes/spec) lists 44.8 V × 29.4 Ah, a 48 V 30 A connector and 1,400 W maximum with external load. Confirm actual accessory pinout, fuse, derating, permission, shutdown behavior and isolation. The [RSD-30L-5](https://www.meanwell.com/Upload/PDF/RSD-30/RSD-30-SPEC.PDF) is 5 V, 6 A. The CPU and SSD peak of 17 W fits nominally, drawing a modeled 21.73 W upstream. Moving the full body 5 V rail onto it would exceed 30 W during scans alone at 34.1 W and reach 54 W peak. Validate cold inrush, startup and independent fault interruption.
- [Aegis pack](https://www.aegisbattery.com/products/aegis-48v-40ah-lithium-ion-battery-pack-nmc-48v-lithium-battery) lists 1,920 Wh, 20 A nominal, 40 A maximum continuous and 80 A for 2 s. Its metric height 142 ±2 mm conflicts with 5.3 ±0.1 in, leaving even the tolerance intervals 2.84 mm apart. Keep at least the 144 mm screening envelope plus supports, guards and leads pending dimensional confirmation. The 36.4 V pack cutoff cannot enforce the 40 V design floor. Verify branch protection, inrush and isolation independently.
- The pack and [charger](https://www.aegisbattery.com/products/54-6v-10a-li-ion-battery-charger-for-48v-batteries) listings show $839.99 and $89.99, PP45 charge and 54.6 V, but identify CRG-4810M and CRG-04810M respectively. The additional sheet conflict in EE44 remains unresolved. The older linked sheet was unavailable for independent retrieval. Obtain exact matching revision, input rating, polarity, termination and approval before considering charging.
