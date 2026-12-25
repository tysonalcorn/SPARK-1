# Fixed audio · one parked S30

[Audio cost map](map.csv) keeps the 21 canonical fields unchanged for every Audio row in the 712-row register. The additional columns are a parallel planning study. No purchase, manufacture, powered test, recording or privacy release. Keep all supplies and data physically isolated and microphones muted.

## One vehicle, USD

| Contribution | Rows | Parts or stock | Material and process allowance |
|---|---:|---:|---:|
| Existing vehicle prices, CARRY | 7 | 49.93 | — |
| Additional conditional comparisons, BUY | 5 | 11.06 | — |
| Pooled raw cuts, STOCK | 2 | 71.56 | — |
| Included hardware, BUNDLE | 1 | 0 | — |
| Soft goods, guard, spacers and carrier, ALLOW | 11 | — | 59.24 |
| Additional acoustic prints, PRINT | 2 | — | 0.45 |
| **28 Vehicle lines** | **28** | **132.55** | **59.69** |

- The other two lines retain **Earlier comparison** scope. E-A7 carries a USD 10.24 reference outside all rollups. E-A-MUTE remains a specific blocker. All 21 unpriced Vehicle rows are mapped here. The separate unpriced earlier comparison remains excluded.
- Pooled materials and allowances come to **$192.24**, including the original $49.93. Increment over the canonical Vehicle subtotal is **$142.31** before service. Only $11.06 of this increment represents additional discrete hardware offers. Never add the full table to existing vehicle prices or count the head or body reference ledgers again.
- Illustrative shop burden adds $342 for 456 attended minutes at $45/h, $93.33 for 160 metal or plastic machining minutes at $35/h incremental machine rate and $2.60 for 78 printer minutes at $2/h. **$630.17 pooled planning total**, including $437.93 service. All rates and timings are study assumptions. Machine hours overlap operator hours for machining. Use once against any overall workshop estimate. Owner labor, shared inventory, engineering, instrumented qualification, rejects, freight, tariffs and tax require separate decisions.
- The two NOX cuts below total $71.56 against a published **$180 order minimum**. Pool only if other committed eligible work covers $108.44 or more, or a shop supplies equivalent stock at a confirmed price. A standalone comparison uses one listed 18 inch bar at $178 instead of the $60.96 cut, plus the $10.60 strip blank. This $188.60 basket clears the minimum and increases the plan by $117.04 to **$747.21** with the same labor assumption. This illustrates exposure to excess stock. Seek a local offcut price before considering either basket.

## Quantity and fit audit

The 74 associated CAD IDs map once each. The two terminal clamp records sit inside the pre-soldered terminal of [3006](https://www.adafruit.com/product/3006), included since June 2024. Preserve all five amplifier records across the two lines. The power lamp and mute switch are separate purchases. Keep the stationary Pico separate from the mast Pico. Four boards use one microphone apiece. The full Adafruit quantities, including four 3421 boards at the 1–9 tier, use the listed piece prices. Catalog stock signals are point-in-time observations, including cached listings. Check exact revision, availability, cut-tape minimums and delivered contents. Price review date 2026-12-25 UTC.

- [75-3422](https://8020.net/75-3422.html) lists one 13-8316 and one 3838 nut. The separate 13-8316 at $0.61 matches the modeled 13.79 diameter, 4.23 head height and 16 length. Both screws at Y ±46 end at X72 on the 10 mm J24 support. There is no mapped M8 nut. Confirm the support taps, thread runout, allowable engagement and load. Do not procure both the kit and bare screws.
- The M5 pairs at Y ±25 use two independent screws and nuts. [75-3656](https://8020.net/75-3656.html) combines the same two items at $0.92 per pair against $0.78 separately. The 14122 envelope agrees. The 13-5310 head diameter exceeds the CAD gauge by 0.12 mm. Reject installation pending actual clearance, thread and access. The 38 other named 14122 positions exclude these two.
- Four Pico screws are additional to S30-B221. M1.6 nominal insertion is 8 minus 1 board and 4 spacer. Verify bottom clearance and pad isolation. The single CEN lot offered ten for $3 with one pack indicated. Use three and retain seven. No head geometry or grade certification assumed.

## Fabrication basis

Use mm, nominal net CAD volumes and one acceptable article per required piece. Material charges are raw purchasing scenarios or explicit partial-stock allocations.

- The 76.2 × 101.6 × 152.4 saddle cut encloses 62 × 99 × 128. About 3.186 kg of 6061 at 2.70 g/cm³ yields 69.379 cm³ or 187 g net, **5.88% volume yield**. Removing 1,110.49 cm³ at an assumed 10 cm³/min takes 111 min, plus 29 min finish and drill time. Allow another 100 attended minutes for workholding, programming and inspection. Verify thin-wall deflection and internal tool access. This is a costly one-off route.
- A 12.7 × 139.7 × 152.4 cut yields five 24 mm strips across the width with five 3 mm kerfs and 4.7 residual. Charge one whole cut. Finish one 124 × 19 × 10 support from a strip, retaining four strips. Net 21.540 cm³ is 46.4% of the selected strip. Allow ten machine and thirty setup, saw and inspection minutes. A 50 mm acetal offcut covers four 4 mm spacers, four 1.5 mm kerfs and 28 mm for grip and trimming.
- Neither cup nor retainer owns a historical mesh. PETG at assumed 1.27 g/cm³ × CAD volumes 8.764 and 2.196 cm³ × 1.25 reserve yields 13.91 g and 3.49 g. Round up separately and allocate 18 g from shared stock at assumed $25/kg. At 3.5 mm³/s with reserve, round up extrusion time and add about 5–8 minutes per job. No slicer or spool purchase claim. Exclude this allocation if a consolidated spool order covers it.
- Soft-item allocations include coupon consumption and offcut waste. Validate gasket compression and sound paths individually. The $32 guard allowance assigns $5 blank and $27 profile and perforation service, excluding manual edge review. Verify unsupported areas, burrs, pull retention and acoustic loss. The 18 × 16 × 1.6 carrier uses the [OSH Park prototype rate](https://docs.oshpark.com/services/two-layer/) of $5/in² including three copies. Round 288 / 645.16 × 5 up to $2.24. Two spare boards, no duplicates of switch or IC. The present gauge does not establish routability or a working circuit.
- **E-A-MUTE hold.** A 4PDT alone cannot interrupt supply, two clocks and two data lines independently. The clock buffer only covers two. Confirm independent gating, fail-muted transitions, powered-off protection, physical lamp supervision, isolated playback reference and no phantom power through data or USB. Still needed are a routed design, actual loom lengths, keyed contacts, relief, protected feeds and supplier pricing. Initial passive references are one 820 Ω lamp resistor, one 10 kΩ discharge, two 100 kΩ biases and one 100 nF bypass. Do not duplicate the mounts already charged. No free or complete harness assumed.

## Reading the map

Match by line_id. cad_ids uses a vertical bar separator. cad_mm3 is the summed volume of those records. For Vehicle rows, purchase_usd equals offers × offer_usd. Zero offers on ALLOW and PRINT lines denote no sourced purchase. Add allow_usd once. service_usd equals (machine_min × machine_usd_h + labor_min × labor_usd_h) / 60. plan_usd includes these three charges. Excluded or blocked lines contribute zero by scope only. Original unit_price and extended_price remain intact. Every release flag is zero.
