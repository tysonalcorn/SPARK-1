# Stationary audio and body sensors

**S30 body reference only. Do not add this subtotal to the head, a whole-body BOM or the earlier audio list.** Keep all domains isolated, shutters closed and microphones muted. No recording, powered work, procurement or fabrication release.

[Ledger](audio.csv) updates the [L8 allocation](../../l8/bom/body-audio.csv) using the [S30 part IDs](../../../../../cad/parts.csv) retained in [L8 positions](../../l8/review/positions.csv). Filtering out the 776 L3 rows leaves 1,257 unique body IDs. This ledger assigns 128 of those once each. The 40 audio records represent ten installed electronic units including four microphones. Two sensor records, 58 mounting records and 28 shell references complete the scope. Counts describe intended installation in CAD. No hardware has been verified. Additional gap rows have zero CAD records.

| Priced subset | Installed units | USD |
|---|---:|---:|
| Four 3421 boards, Pico, switch, clock IC, amplifier, speaker and lamp | 10 | 49.93 |
| Two bare M8 screws | 2 | 1.22 |
| One D455 and one C1 | 2 | 514.00 |
| **Ten priced lines** | **14** | **565.15** |

USD listing observations reviewed 2026-12-25 UTC, including indexed supplier listings that may lag. No stock, quote, minimum order or landed-cost assurance. Use each low-quantity offer, retaining fractional cents before totaling. Exclude freight, tax, tool costs and all TBDs. One C1 offer contains one scanner plus an adapter and cable. Verify kit, contacts and connectors before adding any separate harness. TI price uses the DBVR 1–99 tier, subject to carrier and MOQ confirmation.

## Reconciliation

- The [75-3422 kit](https://8020.net/75-3422.html) contains a 13-8316 screw and 3838 slide nut. Only the screws match the two AD bolt gauges at Y ±46 mm, with 13.79 mm heads, 4.23 mm head height and 16 mm shafts. They end at X72, flush with J24_audio. The two J24 M5 pairs are different fasteners at Y ±25. Confirm tapped M8 engagement, clearance and retention. No additional M8 nuts assigned.
- BA35 joins four IO14 rear heads to four C24S M4 stems by common axes and touching faces. BA36–41 identify shell interfaces only. Keep both slash references in the body ledger. Do not infer a second trim kit, four separate pilot shoes or four new apron panels from the earlier description. The exact apron allocation remains open.
- The PCB, soft parts, fixed wiring, protected supply and disconnect details remain incomplete. The C1 [mechanical drawing](https://dfimg.dfrobot.com/95a9cd2bec674008b039ef43bcd5638e/wikien/cd3c18c5c4346ec9d52757a79b33444b.pdf#page=18) calls for four M2.5 mounting holes. The carrier heads at Z660 and 678 do not establish scanner retention.

## Electrical and visibility gates

- EE32 FU supplies body compute and sensors, normally open with a 23 V loaded floor. Provide separately protected converted rails. Keep FH and ETH isolated from body audio and navigation. MUTE must remove all mic power and signals, with indication of actual supply. VIDEO remains open including HDMI audio and identification paths.
- Preserve the [four port coordinates and stereo slots](../../l8/interfaces/README.md), 3.3 V I²S at 48 kHz with common 3.072 MHz bit clock. Two data lanes plus WS, BCLK and switched power exceed four switch poles. A dual buffer covers only clocks. Require independent hardware gating, no phantom power from data, USB or GPIO, measured lamp fault response and a fail-muted transition. Isolate the amplifier output pair from ground. [3006](https://www.adafruit.com/product/3006) specifies 3.2 W into 4 Ω at 5 V and 10% THD. Reserve actual input and heat after measurements. Verify echo reference, body azimuth and blocked-port rejection independently.
- D455 gauge 124 × 29 × 26 mm. Require local SuperSpeed USB and controlled VBUS with no shield backfeed. [Table 7-9](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf) lists 3.46147 W component power at the stated 720p30 mode. This does not bound startup. In the [depth study](../survey/depth.csv), the shutter intercepts every one of 1,881 sampled −X rays. Omitting it clears those rays, while +X remains obstructed. Confirm actual optical axes, shutter mechanism, opacity, failure state and independent consent indication.
- C1 gauge Ø55.6 × 41.3 mm. Check C1 datasheet v1.1 p. 13. Require [4.8–5.2 V, 150 mV maximum ripple and 3.3 V UART](https://www.slamtec.com/en/c1/spec). Startup 800 mA typical, 10 Hz scan 260 mA maximum at 5 V. At each [sample height](../survey/laser.csv), 148 of 360 rays meet modeled geometry including arm gauges. No full-circle or drop protection credit.
- The two sensor figures alone sum to 4.76147 W before conversion losses. The [stressed head case](../power/README.md) leaves only 3.241 W beyond a provisional 46 W allowance. If both sensors are extra to that allowance, the 116 W envelope already fails. Reconcile the actual FU ledger, USB current, audio peaks and inrush before accepting any simultaneous mode.
