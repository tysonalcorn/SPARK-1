# S46 · Cable return and tray cheek

**Research fit only.** Preserve the entire original Ø4.8 × 873 mm parked cable, both ends, guide, mount, cowl, grip, pan, structural tray and existing fasteners. This is a three-for-two replacement on S45/L23. Only the two IDs in [removed.txt](removed.txt) retire. Read [return.zip](return.zip) in order.txt order, in mm. Run the final host assembly check again after all other changes.

| New part | Retention and removal model | Nominal finish |
|---|---|---|
| S46_rear | S45 M4×30 stations 0–1 at X−56. Remove outward along −Y | Ivory with existing navy and orange rebates |
| S46_return | S45 M4×30 stations 2–3 at X−24. Remove outward along −Y. Open above and below, with a 2.6 mm front return ahead of the lower loop | Ivory, navy below Z389, orange Z389–394. On the outward face paint the 0.6 mm deep rebate at Y−305 navy and the two smaller rebates orange |
| S46_apron | Preserve three bezel M3 positions, open driver recesses and existing tray substrate. Remove toward +X. Extends from X254 back to 188 at the side, 2 mm outboard of the stringer end | Retain S45 tray shader including navy side with recessed orange detail |

**Cost and mass.** Three PETG study pieces replace two. No additional fasteners or stock packs are assumed. The [signed ledger](signed.csv) gives **+104.51445 g** at 1.27 g/cm³ solid density. Paint, actual infill, rejects, supports, shop time and structural retention changes remain open. Try +90° about X for both cheeks and 180° about X for the apron when comparing dry slice orientations. Check rear boss bridging, base curl, support removal and local screw-head fit.

**Access and clearance.** [Checks](checks.csv) record 64 seated, 43 screw, tool or withdrawal-cylinder and 357 sampled cover extraction comparisons, followed by 22 close comparisons against G44 and G45 poses including opened jaw samples. No positive common volume above 0.0001 mm³. Each of the three cover checks removes only its own fasteners and checks 12 rigid offsets to 220 mm. Driver gauges Ø7.2 for M4, Ø5.5 for bezel M3. The old trim_tray is also omitted from the two pose archives where it duplicates the replaced substrate. Parked cable minimum distance to both cheeks is 8.20 mm. The [ray sample](shadow.csv) uses 1,751 centreline stations at ≤0.5 mm spacing against these covers alone. Eclipsed length changes from 476.43 to 833.81 mm viewed from −Y, and 449.47 to 689.01 mm from the oblique S45 camera. This counts projected screening only. The cable remains open at the retrieval side. No routing, flex, deployment, pinch or snag qualification follows.

**Hold.** [Offset tests](offset.csv) show 26 intersections in 120 single-cover comparisons. The 0° and +0.5° sets at X shifts of −0.25, 0 and +0.25 mm clear. At 1° and 0.25 mm shift the bosses bind. The nominal 1.4 mm seam is insufficient even centered at ±1.5°. The [gravity sensitivity](loads.csv) uses absolute moments from each centre of mass about its Y−186 seat and a 28 mm vertical fastener span. At an illustrative vertical 4.5 g the return demands a 16.18 N axial couple force and 10.06 N peak shank shear under ideal sharing. The rear demands 3.58 and 13.83 N. These are demands only. Slim tools, screw length, real insert engagement and pull-through, sheet bending, screw loss and independent retention must all be qualified. Preserve the existing unresolved perch M5 land and do not support a cable pull or tray load from the cover. Keep disconnected, unpowered and separately supported. No build, use or purchase release.

## Replay

From a separate working copy use CadQuery 2.7.0 with Python 3.12. Run `python -B return46.py draft.zip G44.zip G45.zip`, then `python -B shadow.py draft.zip` and `python -B bounds.py draft.zip`. Inputs in order are S45 collar/draft.zip, G44 study, and the frozen G45 study. Geometry and data are original SPARK-1 design studies. Archive serialization may change on regeneration.

| Input | SHA-256 |
|---|---|
| S45/L23 | 276931907bfc182dcfb18a54746f8bdf16283ee8863d16480d5de245a939583e |
| G44 | c7546ed3c9a13aa1bebe99d61cd78bd3870eed482d89f5388d8a824566c8308a |
| G45 | da3f706ebae9e1cf98c349aaa32c97afa5fd4eb3ab9d8dd4dc1f4633a0428136 |
