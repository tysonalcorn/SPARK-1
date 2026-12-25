# Low battery service beside the fixed survey mounts
 
The first 47 comparisons use the former G35 envelope. The next 43 check the revised G36 station and wheel candidates. The full registered stack contains 2,141 records with the G36 heel and key changes. For actual dimensions, sequence and open issues see [the stationary review](../service.md).

**Digital review only. Keep the tray and the low forward route.** The proposed dock occupies part of the panel withdrawal and connector access space. Reserve those operations for a separate, dock-free stage. An upward lift of the installed battery would cut through the new sensor bridge. There is no release for fabrication, access, extraction or operation.

## Registered geometry

The study reconstructs 2,131 records, including service gauges, with the arm folded and 135 tray records retained. Coordinates are millimetres with +X forward, +Y left, +Z up. The 65 added or replacement parts in L10-F and K10 have no positive-volume clash with the other 2,066 records. A front mount nut contacts the right portal at zero nominal gap. This is a placement check only.

| Service condition | Result in the combined model |
|---|---|
| 58 seated G35 records against all installed records | No positive-volume interference. Sensor gap 91.21 mm. |
| Nine-piece cover moving 140 mm forward | 108 sampled placements clear. Continuous outer bounds leave at least 89.50 mm at the sensor group and 13.53 mm at the tray. |
| Dock envelope X310…650, Y±123, Z0…365 | Exposed vehicle gap 41 mm to a wheel accent, 51 mm to tray hardware, 131.76 mm to sensors, 134 mm to retained S33. |
| 35 translating parts through +405 mm, including fork and pin set | Swept boxes clear 2,086 retained records by volume. Lower bounds to sensor group and tray are 111.77 and 31.10 mm. The retained S33 runner gap is 3.5 mm. The G35 guide liner has nominal floor contact. |
| Vertical A30 box to Z780 | Nine L10 intersections including the bridge and four pairs of mount parts. |

## Order matters

1. The digital sequence assumes a stable, independently restrained, isolated vehicle, a secured arm and an empty tray. Keep the dock absent for the four panel drivers and captive cover withdrawal. Two tool paths and five actual cover parts at +140 mm would enter the dock reservation. From +140 through +520 mm the cover swept bounds clear the exposed vehicle by 13.53 mm. At +520 mm the cover clears the prospective dock by 23 mm. Its final storage and the route to bring in the dock still need separate arrangements.
2. With the cover absent, both straight plug gauges including 3 mm boot allowances clear the parked geometry. Both would enter the prospective dock by 15 mm along X. The model assumes isolation, separate lead support and covered, parked terminals before docking. No hot swap, live connector handling or energized service.
3. Reserve the clear dock volume for structure **outside** the moving parts, lead routes and tools. Its bounding box is intentionally hollow in use. Both gate withdrawal bounds finish at X304, giving 6 mm to the dock. The check retains the original landing, fork, pin and keeper. Guide capture, loss of the support bed and power isolation require separate evidence before a gate could be freed.
4. The draw bound removes the two gates, their screws and front stops, and keeps the original G35 landing. It includes a single 4.5 kg pack within a **5.9055 kg loaded subtotal**. The modeled carrier contributes 1.4055 kg. Four lead and connector gauges lack mass. Shop tools and fixtures are separate.

## Lower structure

The initial X45…275, Y±44, Z200…248 support reservation conflicts with `tie1` and `rib-01`. Their overlaps are 24,640 and 14,949 mm³. Retain the Z228 landing over that area. Starting the lower member at X85 leaves only 1 mm to `S9_cap1` and 1 mm to the translating floor. A tighter reservation of X85…275, Z204…245 and X275…920, Z140…245, both Y±44, clears the parked vehicle during axial entry by 4 mm, with 4 mm to the cassette sweep. These are installation reservations. They overlap the landing by design, and any nested or replacement structure must resolve those interfaces with real solids, accessible fasteners and supported load paths.

## Replay

Use Python with CadQuery 2.7.0, NumPy and assertions. Supply the G35 project root, the folder containing S33 `Frame.zip` and `parts.csv`, the head study root containing `l8`, `l9` and `l10`, and an empty results folder.

```sh
python -B headroute.py "$PROJECT" "$S33" "$PROJECT/hardware/head/h48" "$OUT"
```

[Input hashes](sources.csv) pin the 17 required project files. The project and head roots can be separate checkouts. [Inspection](inspection.csv) reports bounds-filtered common-volume tests and selected minimum gaps. [Intersections](overlaps.csv) reports each positive result, with some pairs repeated in subgroup checks. Blank gaps mean distance was not requested. Exact BREP common volumes above 0.00001 mm³ count after requiring more than 0.000001 mm box overlap along all three axes. A swept box overestimates the occupied volume. Distances to swept boxes are conservative nominal bounds. Neither zero common volume nor tangent contact establishes tolerance, load capacity, hand clearance, strain relief or fault survival.

The model uses S30 and the G35 S33 replacement rules, then the A30 seated view in place of the large case, including the compact arches and liners. L8 replaces the L3 records. L9 and K10 apply their registered substitutions. L10-F then replaces 24 records, drops the two obsolete camera heads and contributes 63 parts. Scope covers these interfaces and the stated tool and transfer path. It omits unrelated body-to-body pairs, moving sensor or arm sweeps, docking misalignment, harness motion, assembly tolerances, fixture deflection and personnel access.

