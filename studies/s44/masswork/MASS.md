# S44 • Shared body mass audit

SPARK-1 • Socially Perceptive All-Purpose Robot Kit  
Original engineering study under MIT. No physical test, supplier acceptance or purchase release.

## What the geometry supports

The paired S43 model and L21 direct seat share 1,247 numeric S30 IDs. Every shared solid in **mass44.csv** joins a named CAD occurrence and BOM line. Its ID is the exact assembly key. Position and cad_id are the original S30 keys. The assembly contains other solids beyond this slice. Use the separate L21 ledger for its own 715 solids, leads and six common screws. The six are flagged post_in_L21 and must be charged only once.

| Reference slice | Bodies | Low kg | Working kg | High kg |
|---|---:|---:|---:|---:|
| All shared records including superseded running gear and pack | 1,247 | 33.466 | 40.993 | 48.418 |
| After dropping groups 02-carriers, 03-battery and the six screws | 1,129 | 21.436 | 25.609 | 28.363 |
| Of which parked arm, including provisional grip | 130 | 3.887 | 4.620 | 5.232 |
| Of which outer shell and hardware | 296 | 4.501 | 6.188 | 7.216 |

For the 1,129 records the working mass at geometric centroids gives X9.14, Y−60.86 and Z530.25 mm in the unchanged S43 frame. Forcing every assigned mass to its lower or upper bounding face gives Z452.55 and Z607.26 mm. These are diagnostic sensitivities. They cannot substitute for the actual component centers or the center of a revised assembly. Subtract retired IDs, transform relocated centroids, then add the new receiver, containment, harnesses, protection, communications, operating payload and restraints. Include the operational arm sweep and tray contents separately. A shifted cell or motor center, missing hardware or a mass outside a placeholder invalidates any apparent geometric bound.

## How to use the estimates

- **groups44.csv** summarizes groups. Its last two lines are overlapping alternatives. **rank44.csv** ranks 277 distinct BOM lines in the 1,129-record slice. **no_cad44.csv** separately identifies 59 vehicle BOM lines without S30 bodies, including stock, service and duplicate functional reservations. Reconcile functions before adding anything. These are not 59 new purchases.
- x, y, z are box midpoints in mm. cad_x, cad_y, cad_z are reimported centers of volume. z_lo and z_hi bound the geometry. mm3 is the paired CAD volume. Use the actual mass-center evidence when available. A clearance model, casting void or bounding volume does not establish mass distribution.
- Catalog centers use the cited model's net mass, with a ±10% sensitivity specified by the study except the D455 datasheet's own ±10%. The camera reference is table 3-53. The paired Nanotec modules use the US 3.7 lb listing with one equal allocation per constituent envelope body. Their actual inertia is unknown. Published device references account for only 5.706 kg in the 1,129-body slice. PWR-12 uses a four-pole relay plus illustrative socket alternatives. Do not add PWR-13 on top of this.
- 43 surviving candidate meshes carry material estimates. The working value is the smaller of solid-equivalent PETG at 1.27 g/cm³ and 95% of archived feed. The lower scenario takes the smaller of 60% solid and 80% feed. The high scenario allows 105% solid. Brim, support, infill, slicer configuration and real polymer remain unresolved. The other published meshes are outside the shared scope.
- Mechanical estimates use assumed effective densities in each row. The spread explores geometry simplification, threads and possible material changes. It is not a tolerance or guaranteed range. ME-34 and ME-36 include decorative material without separate buying lines. A different material for rails or the tray pan requires a new estimate. No motor, pack, relay, board or actuator is treated as a solid metal box.
- Unknown component sets use explicit engineering allowances in grams, divided over the row’s subsolids for accounting. The gripper is represented by a 100/250/500 g allocation at the palm, in addition to modeled fingers. No verified force, wrist sensor, end tooling or fall-arrest assembly follows. The four corner supports are a wide provisional comparison only and retire with the running gear. Five clearance/tool solids are nonparts. Four USB route and end gauges have zero allocation here because USB-02 needs one complete independent cable allocation. Zero is never evidence of a weightless required function.
- Values are reproducible accounting precision. Supplier variants, supports, skin attachment, actual filled geometry and weighing remain open. Always retain the difference between this parked slice and the final design. Do not replace the remaining ledger with a convenient blanket reserve.

## Reproduce

Use S43_STAGE as the root containing BOM.csv and studies/s43. PUBLIC_ROOT is the SPARK-1 checkout at 111f0800b9665d278829ec153df25a1536158e7b. The optional second argument may be omitted if the two original reference tables are beside the scripts. Their exact checksums and the paired index and BOM hashes are enforced in mass44.py. No online access is needed.

    python3 -B centers44.py S43_STAGE/studies/s43/results/paired-body.zip S43_STAGE/studies/s43/results/paired-index.csv
    python3 -B mass44.py S43_STAGE PUBLIC_ROOT
    python3 -B audit44.py S43_STAGE

The first command is optional with centers44.csv present. It uses CadQuery 2.7.0 and checks each paired solid's ordering, bounds and volume. Paired-body SHA256 09e9e1dc31090f01630d301da52b92afd04f6959367663681c0a11a12e6020e1. The other commands use the Python standard library. For the original public mappings see [occurrences](https://github.com/tysonalcorn/SPARK-1/blob/111f0800b9665d278829ec153df25a1536158e7b/validation/bom-occurrences.csv) and [mesh records](https://github.com/tysonalcorn/SPARK-1/blob/111f0800b9665d278829ec153df25a1536158e7b/procurement/filament/meshes.csv).
