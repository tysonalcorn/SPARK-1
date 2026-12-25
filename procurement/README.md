# S30 procurement review

Start with [order groups](orders.csv) for sourcing and the [living BOM](../BOM.csv) for design traceability. All numbers apply to the parked S30 reference. No approval to buy, build or energize follows from these estimates.

## Why 508 vehicle lines lacked a price

The original register had 591 vehicle lines and 83 reference amounts. Subtraction counted every shape, annotation and undefined safety requirement with a blank price. A buyer needs fewer lines.

| Route | Engineering rows | What to do |
|---|---:|---|
| PRICED_BUY | 76 | Check the historical or catalog price, stock, pack size and specification. |
| OPEN_BUY | 117 | Two of the nine specific inquiries have new matches to verify. See the nine [specific price inquiries](inquiries.csv), 107 items needing specification or supplier checks, and the common filament allowance. |
| INCLUDED | 54 | Follow the parent. Seven rows carry separate allocations of priced demand consolidated into the 76 priced groups. |
| ANNOTATION | 2 | Apply the indicated finish on the parent. No separate purchase. |
| MAKE | 256 | Scope work in 15 [fabrication lots](lots.csv). The shared service records coordinate the work. |
| PRINT | 58 | Use the 62 indexed parts and [one filament budget](filament/README.md). |
| OPEN_FUNCTION | 25 | Engineer a solution before specifying orders. |
| OPEN_SERVICE | 3 | Define purchased services independently of components and provisional labor estimates. |

The [248 review rows](review.csv) originally comprised 96 dimensional references, 121 unqualified fits, 22 unresolved S30-only entries, four requirement or fit issues and five open needs. They now map to 138 fabrication records, 11 print records, 38 included items, two finishes, 51 possible purchases, six functions and two services. The other 121 non-vehicle rows in the full register retain their scope and prices, outside this calculation.

[Current sourcing evidence](sourcing/buy-review.csv) links all 102 originally unpriced Buy and Buy / fabricate rows. The two named comparisons cover WAGO splices and one Adafruit BNO085. The $702.32 what-if scenario includes these two items and unresolved combinations. It is **not additive**. A zero incremental purchase in this comparison denotes demand pooled into the named parent, never a free part.

Read the comparison scope alongside the demand column. The $702.32 scenario assigns $513.92 to order groups and $188.40 to two unresolved workstation functions, USB-01 and USB-06. Only $34.46 covers the two named matches. These figures describe overlapping subsets of the same scenario. None is a quote. FR-015 compares 76 frame and six tray positions at $30.34, leaving two audio and four battery positions without a comparison. S30-B221 compares four of eight positions. A pack can cover more than one group only if the specifications agree.

## Trace an item

Use `line_id` in the [CAD ownership file](../validation/bom-occurrences.csv) to find design evidence. `cost_disposition` gives the route. `procurement_id` identifies the parent order, design line or shop lot. A lot's coordinator manages the quotation. It incurs no extra charge for the same work. `related_lines` gives context only.

- **Upper arm** — ME-23 through ME-31 and ME-37 share LOT-ARM. ME-34 adds detail to ME-32. ME-36 represents 13 thin finish bodies on ME-35. STOW and E-HAND remain independent [functional gaps](requirements.csv). A finger model supplies no motor, force measurement or fall restraint.
- **Frame** — ME-ST03 owns 30 named T-nuts plus eight system positions. Its 38 pieces cost $14.06 at the historical $0.37 reference. FR-015 combines 82 other frame and tray sites with six similar audio and battery seats for a dimensional inquiry only. Do not assume thread, slot or load compatibility. The 12 profile cuts total 1,944 mm before kerf. The single supplier cut is separate from local processing.
- **Packs of screws** — ME-14, ME-19 and ME-22 have six, two and two additional head positions respectively. Conditional demand stays outside confirmed quantities. Verify grade, finish, grip, access and fit first. No automatic substitution.
- **Power** — PWR-01 is the S30 pack. A removable cassette or an endurance upgrade would replace it. Neither a charger nor a larger pack belongs in the vehicle subtotal here. Confirm battery protection, overcurrent devices, fault energy, actual trip timing and isolation before narrowing PWR-05 and PWR-07 through PWR-19. PWR-06 requires a one-piece offer and verified thermal conditions.
- **Wiring** — LOOM-01 through LOOM-06 separate power and stop nets, survey/USB, fixed rotary connections, supports, arm and base feedback, and acoustic links. Verify the OEM-supplied cable list, maximum routing lengths, flex, gauge and both keying ends. Exclude existing tails and priced cords. Deduct shared metal from LOOM-04 when LOT-COMPUTE owns it.
- **Workstation** — price a compatible DP Alt Mode dock and data interface only after confirming simultaneous DP and data, a compliant cable and positive stow, isolated video without audio or recording, separate consent and hardware disable, and a dedicated robot-side export interface. The HID board alone covers none of these functions. Keep the tether locked out of drive and motion.

## Estimating workshop work

The [15 provisional shop allowances](allowances.csv) cover selected operations only. The [editable assumptions](rates.csv) specify starts, setup time, operation counts, time per operation, inspection, stock and yield. One CAD shape does not imply one machining operation. The first estimate is **$9,196.34** for about 62 shop hours plus material. The sensitivity range is $6,144.23–$14,436.47. No supplier has quoted this design. Confirm tolerances, nesting, process, fixtures, certifications, inspection, rework and delivery before treating any amount as actionable.

1. Calculate labor as setups × setup minutes plus cycles × cycle minutes plus inspection minutes. Divide by 60 and multiply by $115 for shop work or $140 for CNC work. These are comparison rates from the [UH Marine Center](https://www.soest.hawaii.edu/UHMC/MachineShop.php), checked 2026-12-25. Eligibility, availability, actual programming time, minimums and local pricing remain unknown.
2. For metal lots with no stock allocation, divide linked net CAD volume by the assumed yield. Scale by the reference $420.98 for [one 1 × 12 × 24 inch 7075-T651 plate](https://www.onlinemetals.com/en/buy/aluminum/1-aluminum-plate-7075-t651/pid/9714) or 4,719.47 cm³. This normalized comparison does not specify a grade, prove nesting or include minimum-order scrap. Some bodies are gauges. Replace the proxy with signed blanks before costing a fabrication order. LOT-POST includes machining only, because STR-03 already has a reference material charge. Its unallocated stock remains open.
3. For consumable lots divide the stated sample allowance by yield. The two bare board trials and 26 interface groups use explicit planning assumptions. No priced components, programming, full harness termination schedule or certification are included. Low and high scenarios multiply labor by 0.65 and 1.60 and raw allowances by 0.80 and 1.35. Add each unrounded pair before rounding that lot.

4. Keep printing separate. SKIN-02 covers one set of feed materials. The nine-spool $197.91 estimate includes coupons and rework, excluding labor, drying, machine wear and other unindexed pieces. ME-SK references have no additional charge.

Do not add raw discipline totals or treat technical requirements as zero. Obtain a compatible part number, quantity, country, MOQ, currency, extended price, date and public source before assigning a price. The inquiry list asks what the specified reference costs. It gives no compatibility approval. Confirm the rotary configuration, cable mating, exact fastener options and supplier sales territory. Freight, tax, tools, external fixtures, integration, qualification, spares and corrections to failed designs remain outside the estimate.

## Maintenance

Keep base identifiers, quantity allocations, parent links, mapped scope and source records synchronized. Change the source BOM and CAD links together. Update applicable controls in `tools/procure.py`, including explicit inquiry IDs, and refresh the two input digest pins in `procurement/filament/mass.py` only after reviewing changed attribution. Run from the repository root with Python 3.10 or newer.

```sh
python3 -B procurement/filament/mass.py .
python3 -B tools/bom.py --refresh
python3 -B tools/bom.py
sha256sum -c SHA256SUMS
```

Review the generated orders, review matrix, allowances, README and both inventories in the same change. A renamed or additional file needs an explicit inventory entry. Recheck actual fit and safety separately. There is no machine-control code here.
