# S44 · Creator 5 Pro offline review

[Job results](plates.csv) · [Oriented STL geometry](oriented.zip) · [Preset hashes and upstream references](profiles.csv) · [Reproduction](plates.py)

**No physical release.** The R47 relief is modeled in the original cowl solids. Each half has an integral 0.8 mm flash, sill and ribs. Each job uses a single material. Contrasting finish colors in illustrations are outside this slicing study.

[Orientation comparison](orientation.csv) covers four placements per cowl. In the old front-down pose, the geometric center projected outside even the rectangular bounds of the raised lands. The nominal contact area was 2,473 or 2,968 mm². The thin split edge offers only 862 mm², and the upright bottom has 11,169 mm². The chosen outer side wall has a single 102 × 200 mm flat face on the bed. Both homogeneous-solid centroids project at least 19.49 mm inside that rectangle. The coordinate column in the comparison lists the two axis ranges using planar face vertices. These are geometric comparisons, without adhesion or physical stability credit.

The two cowl jobs predict **309.39 g and 8 h 53 min 19 s combined** including support and brim. Each half measures 124.8 × 200 × 109.5 mm after its indicated X rotation. Both have 697 recorded layer changes including support and 1.06 g of brim each. Estimated support is 2.41 g on the negative-Y half and 2.75 g on the positive-Y half. Side orientation leaves the relief vertical. Support separation at the relief and curved perimeter, finish mismatch on the textured side face, accuracy of the horizontal 4.8 mm fastener openings and seam warpage remain unverified.

The tray fascia has three M3 axes at Z 445 mm. Its rear face is on the bed, leaving its decorative front up. The forearm trim uses local Z ±21.4 mm screw centers. Its 10° pose correction precedes rotation about X, placing the broad exterior surface down. Recess cleanup and individual M3 fits need physical verification. These two additional jobs predict 25.92 g and 35.89 g, including 1.68 g and 1.83 g of support respectively.

**All four plates together** predict 371.20 g and 10 h 56 min 59 s, including supports and brims. The tray plate has the smallest padded edge margin of 17.482 mm. The source SHA-256 for model.py is `d11f8dbee9f59a50c4d3f37097820bd0d87406d296ae66b315c7e488ea1cad23`.

## Reproduction scope

From the directory containing S44 model.py run the review script with CadQuery 2.7 and NumPy, using two arguments as in `python3 -B PATH_TO_PLATES_PY L21_REVIEW_ZIP LOCAL_PRESET_DIRECTORY`. The L21 archive is checked by the CAD source. Use the extracted Linux OrcaSlicer 2.5.4 AppImage under `squashfs-root` in the local preset directory with each exact upstream file in profiles.csv saved as `profile-INDEX.json`. Script verifies the launcher, binary and 15 profile digests. Preset inheritance uses the Flashforge filament bases, with modeled 240/235 °C first and subsequent nozzle temperatures and 85 °C bed. Changing to similarly named library bases can change thermal settings even when mass estimates match. These are audit settings only.

Meshes use millimeters, matched directed edges and positive enclosed volume within 0.2% of CAD. The offline run pins Flashforge Creator 5 Pro 0.4 nozzle, 0.20mm Standard @FF C5, Flashforge PETG Pro @FF C5P, Textured PEI, 8 mm outer-only brim, normal automatic support including model contact, T0 only, no tower, no skirt and no automatic rotation or arrangement. Support and brim masses estimate horizontal deposition from relative extrusion using 1.75 mm filament and 1.27 g/cm³. They are subsets of the reported job mass.

The minimum 20.482 mm cowl margin uses all non-custom deposited segment endpoints including brim and support, less a 0.5 mm allowance. Reported line widths are below 1 mm. Travel, machine start and park routines, full carriage, tool-changing hardware, fixture clearances, adhesive performance and actual temperatures require separate checks. No vendor assets or machine files are included. No printer connection or print occurred.
