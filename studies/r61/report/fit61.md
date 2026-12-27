# R61 • Battery volume and rear station

**Reject the low-bay VARTA substitution under the tested packaging rules. Keep the rear receiver as a separate space study.** The 629.7 mm width and original exterior remain constraints. No physical work or charging approval.

## Why one bare pack can clear and still fail

The [VARTA 092 sheet](https://catalogue.texim-europe.com/getfile.ashx?id=143648) gives 330 × 80 × 230 mm. The [handbook §§6 and 11](https://www.varta-ag.com/fileadmin/varta_storage/downloads/products/power/ASB/VARTA_Handbook_EasyBlade-V8.pdf#page=29) requires distributed support, filtered fresh air and 50 mm clearance at both fan and opposite faces. Its cooling section excludes the Baby variant. EE59's full 430 × 80 × 230 rectangular reservation assumes opposite ends of the long axis. Manufacturer confirmation of the installation drawing and airflow path remains necessary.

- Neither proposed empty bay accepts the core in any orthogonal orientation. The original 104 removals leave 2,367 host solids, including lids. I conservatively discarded **128** complete solids whose vertices all lie in either published retirement envelope. This intentionally ignores extra obstacles and needs no private removal list.
- The remaining 42,492 native vertex witnesses exclude **all 95,088 sampled cells** across four possible orthogonal orientations within X −282…348, Y −346.7…283, Z 100…485 mm. Two more orientations are too tall. An independent sorted-coordinate search finds at least two vertices 5.1 mm inside each cell-center box. At most 5 mm translation per axis leaves positive penetration. This excludes continuous translations of that reservation, not arbitrary shapes, angles or a redesign.
- The bare-box grid left 120 unresolved cells. A new positive witness at X −282…−202, Y ±165, Z 200…430 mm clears the intact S55 model, including a straight 250 mm approach from the rear. This places one slab **outside the rear panel** in the receiver recess. It intersects five mobile receiver parts. Extending for cooling hits both aft lids, S25_line and S46_rear. No terminals, support or second pack fit follows.
- The tower comparison's U counts stay at 20 seated and 20 swept after cover removal, but the pull adds S46_apron and T26_keeper_M3x20_0_0. D goes from 25 to 31 with six new conflicts. Retain distinct service and installed inventories.

## Receiver decisions

All seven seating gauges clear S55, yet two lower Ø5.6 mm pilot extensions at X −178.5 strike the walls even after both rails are excluded. Eight clear tool axes give no drilling or retention credit. Remove the supported module before the four blocked panel approaches. Namespace both feet and both posts before merging, since their four IDs already identify different chassis solids.

The [Delta MOOVair 01 sheet, pp. 3–4](https://psu.deltaww.com/en/products/download/Datasheet/MOOVair%2001%2048V#page=3) specifies contact cooling for the mobile pair and heatsink or contact cooling at the primary pad. The modeled primary backing budget leaves **0.5 mm** between faces, with no thermal interface specified. Of 36 alignment trials, 12 satisfy separate scalar limits but only four have positive margin to both upper bounds. Require the approved combined gap, offset and tilt map, thermal interfaces, foreign-object protection, mounting and strain-relieved leads before integration.

## Replay

Use `python3 -B fit61.py TABLES` with EE59 `hardware/electrical/ee59/tables/` members envelopes.csv, coverage.csv, docktests.csv, rear59.csv and station.csv. This checks inventories and aggregates. Append `--cad S55.zip` for independent solid and vertex checks using CadQuery 2.7 and NumPy. Requires EE59 rear59.step beside the tables folder and S55 `studies/s55/out/S55.zip` beside its original body.csv. Native files remain separate. Source EE59 SHA-256 `2e2279bb0a73308e5f803c53ab88876d933002b6afb5015fc73108c5ffe2dd2c`. Native S55 hashes are pinned in the script.
