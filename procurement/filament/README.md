# S30 filament review

**Budget $197.91 once at `SKIN-02` for the planning case.** This comparison covers nine one-kilogram spools of Flashforge PETG Pro for the 62 indexed meshes, including an allowance for retries and four hypothetical samples. Six rolls cover ivory and one each covers ink, navy and steel. All other print costs remain open. The parked S30 BOM keeps this allowance outside its priced vehicle subtotal.

## Coverage and ownership

- [Mesh evidence](meshes.csv) maps each 3MF to one installed CAD position, SHA-256, owning line, orientation and historical estimate. The 62 occurrences span **58 BOM lines**. Their original classifications are 38 print candidates, 13 under review and 11 marked for fabrication. This screen does not select a manufacturing route. If a candidate moves to a purchased or fabricated assembly, remove its feed before adding that assembly price.
- [Ownership table](crosswalk.csv) preserves all 712 line IDs in order. Sum the single populated `planning_allowance_usd` field only. The 58 lines carry no additional filament cost. Four feed references, `ME-SK05` through `ME-SK08`, independently reconcile the historical grams by color. The other 649 lines are outside this mesh set.
- All 62 records have installed positions. There are **zero indexed coupons**. Reserve grams and hours for samples are assumptions only. The estimate excludes parts missing from the index, gauges, fixtures, inserts, finishing, tooling purchases, wear, labor, power, shipping, sales tax and tariffs.

## Material and machine time

| Case | Gross kg | Occupied hours | Feed value | Whole rolls | Whole-roll cost |
|---|---:|---:|---:|---:|---:|
| Historical recipes | 5.737 | 165.53 | $126.15 | 8 | $175.92 |
| Planning | 6.474 | 199.07 | $142.36 | 9 | $197.91 |
| Stress | 8.049 | 296.03 | $176.99 | 11 | $241.89 |

Select one row and one cost measure. Feed value prorates gross grams at the nominal spool rate. Whole-roll cost assumes empty inventory and no credit for remnants. The [case totals](scenarios.csv) sum unrounded [color estimates](colors.csv). Stress adds a second navy spool because 987.5 g exceeds the assumed 950 g usable on one roll.

- Historical values come from `print/index.csv` with 100% yield and full nominal roll use. The archived offline Creator 5 Pro study used OrcaSlicer 2.5.4, a 0.4 mm nozzle, 0.20 mm layers, four walls, four top and bottom layers, 15% sparse fill and an 8 mm brim. Use its gross feed once, including whatever support and brim the study modeled. Of 37 standard and 25 tree labels, the support recipe for `H9_LCD_cup` remains unverified.
- Planning assumes 90% yield, 97% usable per spool, one 25 g sample taking 45 minutes per color and 10 minutes of extra occupation per attempt. Stress uses 75% yield, 95% usable, two 50 g samples taking 90 minutes each per color, 15% longer candidate runs and 20 minutes extra per attempt. These are sensitivities without measured success rates.
- Divide each candidate's feed and hours by yield to allow full-loss retries. Apply the runtime multiplier to candidate hours only. Add samples once, then setup time on expected attempts (62 divided by yield plus sample count). At an illustrative machine rate of $1 per occupied hour, planning would add $199.07 separately. No hourly fee enters the material estimate.
- Pack expected grams per job, including proportional retry reserve, and individual samples by color, largest first into the first roll with enough capacity. In all cases the estimated packing matches the per-color aggregate lower bound. This allocation cannot guarantee that a particular failed job can restart on a partly used roll.

## Evidence and reproduction

[Price inputs and listing IDs](prices.csv) record US comparisons checked 2026-12-25 UTC for 1.75 mm, 1 kg PETG Pro. USA Tool Depot listed [black](https://usatooldepot.com/products/flashforge-petg-pro-filament-1-75mm-black-3d-printer-filament-1kg-2-2lbs-spool-dimensional-accuracy-0-02mm), [white](https://usatooldepot.com/products/flashforge-petg-pro-filament-1-75mm-white-3d-printer-filament-1kg-2-2lbs-spool-dimensional-accuracy-0-02mm) and [blue](https://usatooldepot.com/products/flashforge-petg-pro-filament-1-75mm-blue-3d-printer-filament-1kg-2-2lbs-spool-dimensional-accuracy-0-02mm) at $21.99 each. [Walmart gray](https://www.walmart.com/ip/15012152619) was out of stock. Its $21.99 regular reference replaces an unavailable $16.71 promotion in the comparison. Exact shade, stock, revision and landed price require confirmation. The finish names are color targets. No metallic filament is assumed.

The script integrates signed triangle volumes over 713,742 triangles. All 62 meshes passed the directed edge pairing check. Their volume sums to **4,659.9787 cm³**, within 0.083441% of the corresponding CAD volume for each individual part at the reported precision. The [white PETG Pro retail specification](https://www.proshop.pl/Drukarka-3D/FlashForge-PETG-PRO-1000g-White-3D-Printing-Filament-Drukarka-3D/3141611) gives a comparison density of 1.27 g/cm³. A fully dense equivalent would weigh 5.918 kg, or 5.778–6.058 kg using assumed densities of 1.24–1.30 g/cm³. Neither this equivalent nor gross feed establishes installed mass. Shells, infill and disposable material require separate accounting.

From this directory run `python3 -B mass.py ../..` with Python 3.10+ and the matching reviewed tree. Only the standard library is needed. The script checks four source file hashes, all 2,033 CAD ownership records, eight archive inventories, each 3MF digest, geometry and feed references before rewriting the four result tables locally. A revised BOM or mesh set requires a renewed ownership and price check. No new slicing, physical measurement, machine commands or fabrication approval are included.
