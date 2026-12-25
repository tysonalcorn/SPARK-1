# L11 • Fixed sensing, tray clearance and restrained service

**Independent review only. Keep the vehicle parked, covered, supported and isolated.** No fabrication, purchases, physical access, lifting, battery exchange, power, autonomous motion or recording authorized.

[Three illustrated CAD sheets](SPARK-1-L11-Review.pdf) · [Engineering notes](methods.md) · [Bench restraint](neck/README.md) · [Head and audio costs](home/README.md) · [Incremental register](delta.csv) · [Reproduction](replay.md)

## Decision

Retain the L10-F front and rear C1 units, forward D455, protected eye and articulated head. Carry **seven body-fixed short-range boards and eight floor boards** into a controlled fit review. Keep the tray and assess it empty first. The mounting proposal leaves nominal cassette travel open. It does not provide the missing independent support or any safety-rated sensing.

| Measured from the digital model | Consequence |
|---|---|
| [300 mm radius](results/near.csv) with folded arm, empty tray, 1,440 upright targets | Dual C1 misses 113 targets, or 117 with a 3 mm inward displacement. All reach a candidate short-range field in the alignment screen. |
| [290 mm](results/near.csv) | 32 challenged gaps, rising to 40 with the inward displacement. Some targets lie within the body footprint. No all-around clearance claim. |
| [Tray](results/cargo.csv), 106 × 78 mm footprint at 1 m target radius | A 70 mm load masks 22 of 360 directions in the five-plane test. The 60 mm load masks 14 in the lower test. The 40 mm check gauge is for inspection only. |
| [Floor](results/floor.csv) | 2,320 modeled rays miss the parked vehicle, including the caster sweep volumes. The projected gaps still permit drop-offs and narrow obstacles. No stair, elevator or person-protection credit. |
| [Transfer](results/combined.csv) | 93 nominal checks clear with at least 87.001 mm from the 35 draw boxes to the changed sensor hardware when the four reshaped side skins are excluded. Including those panels drops the minimum to 39.228 mm. Other retained surfaces are much closer. |
| [Service](results/boot.csv) | The enlarged connector gauges foul the drawbar. The cassette can lose support. Keep it locked. The vertical route remains rejected. |
| [Neck](neck/roots.csv) | The installed anchors lack full support. The separate 7.511 kg fixture is a bench alternative. Never fit it to the vehicle. |

The [102 original BREP records](results/mounts.zip) replace seven bodies and add 95, including the two gauges per purchased board. Together with the [2,131-row input](results/assembly.csv) that gives 2,226 records in the seated comparison. The illustrated full view omits eight caster tool and sweep gauges and the clear eye cover. Parked height is 1,219.2 mm to the mast tip. The cheek, iris and mast geometry stay unchanged. The amber material and exposed pupil locate the separate lens. Both physical shutters and isolation remain mandatory.

## Cost and ownership

| Additional comparison only | Quantity | USD each | USD extended |
|---|---:|---:|---:|
| [Pololu 3415](https://www.pololu.com/product/3415) | 7 | 21.11 | 147.77 |
| [Pololu 3692](https://www.pololu.com/product/3692) | 8 | 12.83 | 102.64 |
| [M2 × 6](https://boltdepot.com/Product-Details?product=6363) | 30 | 0.10 | 3.00 |
| [M3 × 8](https://boltdepot.com/Product-Details?product=6379) | 10 | 0.06 | 0.60 |
| [M3 × 16](https://boltdepot.com/Product-Details?product=6382) | 8 | 0.06 | 0.48 |
| [M3 nuts](https://boltdepot.com/Product-Details?product=4773) | 8 | 0.07 | 0.56 |
| **Partial catalog increment** | | | **255.05** |

Catalog observations on 2026-12-25 UTC use the five-piece tiers for the boards and single-piece prices for fasteners. These are conditional comparisons. Mounts, panel operations, insulation, clips, cable assemblies, electronics, freight, inspection and qualification remain open. The head and audio comparison already covers **279 vehicle rows and 807 existing CAD occurrences**. Its $8,901.18 owner-panel option saves $147.63 against equivalent shop finishes. The larger nominal $617.03 saving comes from matching stock before freight and shop acceptance. Both compare partial scopes. They cannot be added to the vehicle roll-up.

Use [ownership](results/ownership.csv) for the 102 records. Keep existing IDs SENS-06 and SENS-07, currently OPEN_FUNCTION. Replace their quantities and prices only after review. Keep EE34-08 as a unit reference and E-DOWN as a superseded comparison. No second charge for a sensor chip, any existing housing, the head or the prior arm. Requote edits to L10-SN18, S-P9_L_rail and the four S-T8_U0 skins, updating cut and filament estimates in place. Retain unresolved rear close protection and SENS-08 independently. Never paste the candidate statuses into the root tables without schema reconciliation.

The existing 30-nut offer across S30-B213, B216, B223 and B224 is the same $2.10 in G35 and L10. Count it once if approved. Only the **eight additional** M3 nuts appear here. The L10 classification correction allocates $68.2804 to historical references, splitting the two $4 Picos. The earlier $333.9329 subtotal is unchanged. The [279-row map](home/overlap.csv) preserves the published ownership and the independent planning categories. No root inventory or canonical price is changed.

[Fixture stock](neck/BOM.csv) is excluded from the vehicle. Even the $690.03 bench comparison still requires outside machining, rated supports and independent proof. All numbers describe planning cases.
