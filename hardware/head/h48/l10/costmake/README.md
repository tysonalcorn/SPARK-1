# Head fabrication allowances

**Planning model only.** The [mapping](mapping.csv) covers the 120 unpriced Head / Vehicle rows marked Fabricate in the public 712-line BOM. There are no Print candidate rows in this subset. All 241 assigned CAD occurrences resolve once. Keep the canonical quantities unchanged. Charge each [batch](batches.csv) once, never per feature or per print.

| USD, partial | Priced stock | Direct labor | Labor burden | Equipment | Sum before open costs |
|---|---:|---:|---:|---:|---:|
| Canonical subset | 1,578.76 | 3,370.99 | 1,179.84 | 2,151.88 | **8,281.47** |
| K10 net change | +20.90 | +193.05 | +67.56 | +129.17 | **+410.68** |
| With K10 | 1,599.66 | 3,564.04 | 1,247.40 | 2,281.05 | **8,692.15** |

Select one total in [summary.csv](summary.csv). These are estimates for custom work, with **additional costs TBD**. They exclude purchases assigned elsewhere, harness production, PCBA population, final assembly, design effort, dedicated tools, finishes, qualification, freight, taxes and margin. A zero in a priced column means no known amount included. No quote, purchase, slice, build or physical approval.

## Stock and batches

[Blank reservations](blanks.csv) are in mm. They derive from the registered S30 bounding boxes and the L8 ID crosswalk. CAD mass proxies guide process selection and need confirmation against actual materials. Vendor links are in the batch table. USD observations and public stock references were reviewed 2026-12-25.

* **Aluminum** uses a conservative one-off stock basket. Sort the 67 plate parts by longest side and pack shelves on a 304.8 × 1219.2 × 12.7 sheet. Leave 4 mm total extra per planar dimension and at least 0.6 in thickness. The last shelf ends at 1128.8. The 18 thicker parts reserve 562.85 of 609.6 on 101.6 square bar. Two F3 blanks reserve 596 of 609.6 on 38.1 × 76.2 bar. Rotations use only box axes. Price references SHOP-B1/B2 do not establish stock on hand. Verify grain, available thickness, workholding, tool radius, internal corners and distortion before relying on this allocation.
* **Turned stock** reserves axial length plus 6 for cutting and facing. Three Ø15.875 × 304.8 bars use 294.78, 289.8 and 199.4. The STR-04 price is a proxy for new material. Six larger profiles reserve 147.1 on one Ø50.8 × 304.8 bar. Cylindrical dimensions assume compatible profiles. Resolve rivet ductility, temper, splines, retention and nonround features separately. The model checks reserved rectangles for overlap. Material covers the first batch. Extra stock for rejects depends on which pieces fail.
* **K10** replaces F3 according to [options.csv](options.csv). A 2 × 24 inch 4140 price compares stock cost only. Certified 42CrMo4 +QT remains mandatory for the [rail study](../neck/README.md). The four washers reserve 30.4 of the third small bar's remnant if its hardness, stock tolerance and finish allowance qualify. Omit the K05 allowance if already carried as L9-N05. No K03 screw or K06 consumable included.
* **PETG** pools the 19 selected bodies. CAD proxy 756.134 g × 1.25 for supports and purge / 0.85 yield gives 1,111.962 g and 61.78 printer hours at an assumed 18 g/h. The comparison uses two 1 kg test-color spools at [USD 18.99 MSRP](https://us.store.bambulab.com/products/petg-hf?id=654943233990885389). If pooling with other shells, remove the USD 37.98 lot first and round combined requirements by compatible color and material. Replace this proxy with actual oriented slices, failed-print evidence and support-removal trials. S30-B169 represents the original quadrants. Do not add a second full set on a guard revision.
* **Optics and flexible parts** need material and tooling decisions. A clear sheet is a forming benchmark only for B045. Its 8.56 deep envelope exceeds the sheet thickness. No optical performance or process suitability follows. B066/B072 are pending kit checks, B099/B100 belong with harness work, and bond layers receive no separate price.
* **Boards** use [OSH Park's two-layer comparison](https://docs.oshpark.com/services/two-layer/) at USD 5 per square inch for three copies of each design, conditional on 1.6 mm and process compatibility. The 36 × 33 and 23 × 17 outlines give USD 9.21 and 3.03. The 1 mm annular B018 is unpriced. Omit these board allowances if a turnkey PCBA price includes substrates.

## Hours and sensitivity

Each batch carries explicit setup and first-run assumptions. For example, the plate batch assumes 12 h for programming and setup across large panels, smaller profiles and detailed cuts, 18 h machine occupancy and 6 h handling, deburring and checks. These are budgeting judgments pending CAM and timed trials. No feature-level cutting times were measured.

* Equipment hours = first-run hours / assumed accepted yield. Hourly machine-only costs of USD 45 for milling, 35 for turning and forming, 15 for bench equipment and 1 for printing represent capacity, maintenance and energy. The [US shop-rate comparison](https://noxmetals.com/resources/shop-rate-calculator) includes labor. Never add a quoted shop rate to this stack.
* Paid hours = setup + attended fraction × equipment hours + finishing hours / yield. The 119.33 paid hours and 114.45 machine hours overlap. The [BLS machinist median](https://www.bls.gov/OOH/production/machinists-and-tool-and-die-makers.htm) of USD 58,750 per year divided by 2,080 gives about USD 28.25/h. Labor burden is an assumed 35% uplift. The [June 2025 private-industry comparison](https://www.bls.gov/news.release/archives/ecec_09122025.htm) suggests a higher ratio of roughly 42% of wages. Such an uplift would add about USD 236 over the baseline.
* Changing all paid and equipment hours by ±25% would move the canonical subtotal by roughly ±USD 1,676 with priced stock unchanged. This sensitivity does not bound unresolved costs.

## Replay

Run `python3 -B estimate.py` from this directory in a scratch copy with the canonical BOM and cad/parts.csv at the project root. Pass the absolute path to a separate public BOM checkout as the optional first argument if needed. Keep the L8 parts list and the L9/K10 registers available alongside this study. The script checks the BOM digest and coverage, validates reservations and writes all five tables. Keep assertions enabled. Costs round by batch before aggregation.
