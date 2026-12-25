# Cost basis, sources and digital replay

All project solids are original analytical shapes or transformations of the [registered assembly](../../cad/parts.csv). Product sheets and product pages are external references. No supplier CAD, instructions or images are bundled. See the [MIT license](../../LICENSE) and [third-party notices](../../THIRD_PARTY_NOTICES.md).

## Sources and costs

| Candidate | Check before selection |
|---|---|
| [Aegis ABL-024030P](https://www.aegisbattery.com/products/aegis-24v-30ah-lithium-ion-battery-pack-nmc-24v-lithium-battery) · [manual](https://cdn.shopify.com/s/files/1/2622/4394/files/AegisBattery-ProductManual-ABL-024030P.pdf?v=1760306572) | 4.5 kg, $419.99, 232 × 151 × 71 listed, 15 A nominal and 30 A max continuous, SB50 and PP45. Envelope takes the larger metric or imperial upper bound per dimension. No authorization for a clamp direction or unsupported exchange. |
| [Aegis ABL-024060P](https://www.aegisbattery.com/products/aegis-24v-60ah-lithium-ion-battery-pack-nmc-24v-lithium-battery) · [manual](https://cdn.shopify.com/s/files/1/2622/4394/files/AegisBattery-ProductManual-ABL-024060P.pdf?v=1760307282) | 9.2 kg, $819.99, 252 × 195 × 140 listed, 30 A nominal and 60 A max continuous, SB120 and PP45. Protect the soft enclosure and verify actual connector variant. |
| [5 A charger](https://www.aegisbattery.com/products/24v-5a-li-ion-battery-charger) · [manual](https://cdn.shopify.com/s/files/1/2622/4394/files/24V5A-P-NMC-10072019.pdf?1137=) | $29.99. Resolve PP45 versus IEC C14 output conflict. No charging credit. |
| [10 A charger](https://www.aegisbattery.com/products/29-4v-10a-li-ion-battery-charger-for-24v-batteries) · [manual](https://cdn.shopify.com/s/files/1/2622/4394/files/24V10A-M-NMC-10082019.pdf?1139=) | $69.99. Resolve CRG-2410M, CRG-02410M and CRG-024010M suffixes. |
| Anderson [SB50](https://p1.aprimocdn.net/idealindustries/d7c0a682-e691-4b60-8e76-b3f000737d74/ap-web_product-assets_default_data-sheets_ds-sb50_Original%20file.pdf), [SB120](https://p1.aprimocdn.net/idealindustries/c5f21dc4-7a2b-405e-a152-b3f000737be1/ap-web_product-assets_default_data-sheets_ds-sb120_Original%20file.pdf), [PP15/45](https://p1.aprimocdn.net/idealindustries/5d665ad6-38c3-4088-98b6-b3f0007370ef/ap-web_product-assets_default_data-sheets_DS-PP1545_Original%20file.pdf) | Nominal SB50 average mating or unmating force is 44 or 67 N by variant. SB120 average is 89 N and mated envelope 104.6 × 46.4 × 20.6. Neither average limits the worst case. No disconnection force may act as a transfer load. Verify keyed connector, hand access and terminal shielding independently. |

A30 and A60 are alternatives, each using one sealed pack with its own BMS. Never infer a complete installation rating from current alone. The parked battery and charger remain separate IDs. Confirm the matched charger, isolation and maximum DC fault current. No person should be handling live exposed pins. Any swollen, damaged, unusually warm or jammed module invalidates the service scenario.

The [new comparison rows](increment.csv) include two optional additional A30 packs in one excluded spare row, six M4×10 at $0.08, six M4×16 at $0.10 and eight locknuts at $0.08 per cartridge. The $1.72 is catalog arithmetic before engineering fit, shipping and tax. Do not infer stock compatibility. One extra, instead of two, applies to the two-start option. A60 and its charger are already excluded electrical comparison candidates. The [priced head nut replacements](pricing/nut-price-replacements.csv) use existing IDs and are wholly separate from these branches.

### Operation allowances

[Allowance table](results/allowances.csv) uses visible setup, per-piece work and inspection minutes at $75, $100 and $150 per hour. No shop or vendor quote. Preliminary 7075 area allocation uses the parked [STR-03 reference](https://www.onlinemetals.com/en/buy/aluminum/1-aluminum-plate-7075-t651/pid/9714) at $621.66 per 25.4 × 304.8 × 914.4 plate with 80% utilization. This is only an allocation proxy. Do not charge a full plate plus a fractional allocation or assume an offcut exists. The 2 mm sheet proxy assumes $16/kg and 70% yield. Thick billet assumes $25/kg and 80% yield. Both are planning assumptions at 2.70 g/cm³. All blanks need actual process, corner, bend, orientation, stock-size and supplier review.

| Use once per indicated configuration | Minutes | Mid labor USD | Allocated raw material USD |
|---|---:|---:|---:|
| Common offset cover and returns | 178 | 296.67 | 74.94 plus unpriced new slice |
| A30 guide conversion | 256 | 426.67 | 140.52 plus guides and pads |
| Each A30 cassette | 482 | 803.33 | 159.92 plus insulation |
| Alternative A60 supports | 535 | 891.67 | 297.10 plus liners |

The resulting prototype cassette is expensive. Reusing a simple machined guide and replacing the large machined handling beam with a proven commercial fixture would be worth reviewing. A single charged spare costs more than its battery alone. No price includes qualification, external restraint, dock, monitoring, cable, residual-energy discharge or isolation hardware, inspection by a qualified shop, freight or tax. Do not combine these allowances with a system estimate for the same surfaces. The [S30 roll-up](rollup/README.md) is a separate baseline review.

## Reproduce

Use Python 3.12, CadQuery 2.7.0, NumPy 2.3.5, assertions enabled and empty output locations. The [saved outputs](results/) are inert review evidence. The simulation modules use the same S33 original engineering candidate in addition to the public S30 solids. The S33 input folder needs its ordered Frame.zip, parts.csv and mass.csv. Input registers are pinned by digest and BREP records checked against their volumes and extents. Use the matching mechanical comparison snapshot or stop and requalify changed inputs. No files are fetched.

From the project root, replace S33_RESULTS below with the matching input directory. Both CAD modules create their own output folders. For the moment ledger, place both generated CSV and ZIP sets together in a new directory named COMBINED. Their filenames are disjoint.

```sh
python -B studies/g35/verify.py
python -B studies/g35/fit.py S33_RESULTS fixed-study
python -B studies/g35/cassette.py S33_RESULTS swap-study
mkdir COMBINED
cp fixed-study/* swap-study/* COMBINED/
python -B studies/g35/loads35.py S33_RESULTS COMBINED mass-study
python -B studies/g35/challenge.py mass-study compare-study
python -B studies/g35/branches.py proposed-increment.csv
python -B studies/g35/allowances.py proposed-allowances.csv
python -B studies/g35/rollup/rollup.py . fresh-rollup
python -B studies/g35/pricing/compare.py .
```

The last two checks target the original 712-line snapshot. The price source pins should reject a changed register. Regenerate and review against a later source rather than silently inheriting totals. Never append the occurrence maps or the alternate purchase records blindly. Validate one installed PWR-01, 1,944 mm of extrusion excluding setup and trim, and mutually exclusive ownership before refreshing the maintained public register. All geometry is for review, including the split clamp and the service support. No slice or energized behavior is represented.
