# S46 split pack cross-check
Digital fit and cost comparison only. No purchase, assembly, withdrawal or operating release.

Input archives use the pinned S46-full.zip, G46-frozen.zip and split/crowns.zip in the scripts. Use the corresponding ledger and split-cover.csv (SHA256 ccaa87d31547ac033f197b349f62ecf0a362ebc4349112dab2dd2046f0b2cbee). From a writable scratch folder with CadQuery, run in sequence.

    python inspect_split.py S46-full.zip SPARK-1-G46-frozen.zip
    python lanes.py crowns.zip
    python seats_new.py crowns.zip
    python reconcile.py ledger SPARK-1-G46-frozen.zip
    cp split-summary.csv before.csv
    python reconcile.py ledger SPARK-1-G46-frozen.zip split-cover.csv

Starting at 2035 records, remove 16 W9 upper pieces, substitute two rails and two rear T8 panels, add 28 G46 items including two empty terminal reservations, and restore 16 revised W9 pieces. This yields 2063 records, excluding four G46 caps. Both lower nose flashes remain. Rack stock and inert hardware account for 7.59358982 kg of the 20 kg moving-equivalent provision. The 12.40641018 kg remainder stays at (0,0,205) mm. The first moments use signed kg mm. Cover plastic uses 1.27 g/cm³ and rail metal uses 2.70. The task park mass moves from 103.355238 kg to 103.618522 kg. G46 alloc.csv full HJ2 90 alternative adds 0.71109149 kg only as a sensitivity. The motor alone substitutes G46-15 at $859 for E-G-S at $799, with root hardware, machining and fall protection open. The four modules at G46-22 list $971.96 as a reference only.

Seat common volumes are in mm³. Each side draw proxy spans X ±165, |Y| 177 through 505, Z 205 through 333 mm. The center upper flash alone obstructs it by 5953.143 mm³ per side. Remove the corresponding three upper crowns, three sweeps and attached flashes before any simulated draw. The clearance run uses Z205.01 and excludes module, terminal, tray and M4 records from stationary obstacles. The early M6 driver check omits P9, W9, T8, T9 and S9_cap pieces and is a sequencing condition. Eight late tool gauges hit rails and doors. Neither draw test demonstrates independent support, safe cable and connector release, fastener capture or actual service. Wheel contact loss, traction, arrest and all six factored 6.35 mm lip screens remain open or failed. Do not treat the 20 kg allowance as actual verified hardware.
