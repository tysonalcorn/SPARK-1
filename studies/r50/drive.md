# R50 independent review of G46 drive and S46 support

**No support, motion or fabrication release.** Run `python drive.py` in this directory with CadQuery 2.7. The geometry and numerical checks use only the extracted G46 and S46 studies. All distances are in mm.

## Critical retention defect

The M12 inboard screw cannot clamp the backup roller to the cheek as drawn. Its Ø18 head is entirely inside the Ø26.3 through-hole, leaving **4.15 radial clearance**. No inward bearing plate spans the hole. Both five-solid roller groups clear their respective cheek at axial outward offsets of 0, 1, 5, 10, 15 and 22.1. This tests local capture, not complete removal through the vehicle. The screw can move with the stub. Do not count the nominal 18 kN preload assumption as a clamp on this joint.

This condition occurs in all three S46 native assemblies, with 2,035, 2,063 and 2,077 solids. All 68 G46 gear records agree in bounds and volume on the first assembly. Only the two rails differ in the latter two. The roller starts 2 above the floor. Before crediting its reaction, provide a metal load spreader that positively spans the bore, control the 0.2 pilot recess against the cheek stack, add independent axial retention and show service clearance, thread, bearing race and shock load paths. A larger fastener head alone does not validate the cantilever.

## Quantitative bounds

* Independent supporting-line calculations reproduce all 320 G46 hull results within 0.00001. With hypothetical capture, worst static and 0.05 g margins are +23.73 and +5.79. At 0.10 g, 20/80 are negative. Separate 22.2 N contact fails 37/80. Removing credit for backup rollers makes 64/80 static comparisons negative under the same ±24 planar uncertainties and 1% grade.
* Using S46's separate electrical ledger, the parked 80 mm shoulder case (103.593 kg) projects **33.37 outside** the remaining triangle on front-right contact loss without a roller, even at nominal CG on level ground. The 90 mm sensitivity (104.305 kg) misses by 34.22. With hypothetical capture and G46 uncertainties, the respective 0.10 g minima are −1.31 and −2.23. These are parked comparisons, not a full pose sweep.
* A 53% front-right share is statically admissible in both electrical cases. The factored 6.35 lip asks 24.50 and 24.67 N·m. At 2 settling and 1° roll the G46 circular-section screen with 0.01 spacing gives +0.363 clearance at 10° skew and −0.284 at 15°. Loaded tire profile, independent edge contact and floor compliance are unknown.
* At 70% of 110 kg, one active M6 with 75% moment transfer through the tie gives 11.935 kN equivalent versus the study's 11.6 kN comparison. Full transfer needs the open cheek to withstand a 0.744 deflection sensitivity versus 0.25 pilot clearance. The 50 ms one-side braking model reaches zero rail speed at 12.61 ms with 8.93°/s yaw. A 22.2 N offset and 1% grade static case needs 23.57 N·m counter-yaw. Neither predicts a power-loss stop.

## Source boundaries

The [MTA WDG135 family table](https://www.mta-innovation.com/en/products/wheel-drives/) gives 700 W, 48 V, 24 N·m rated, 283 rpm and 75 N·m maximum. G46 uses 23.6 N·m. Its exact suffix PDF was unavailable for independent confirmation. Both comparisons fail the 53% example. Require the actual continuous envelope at 4.24–8.49 rpm, brake timing and stopping energy, release power and attachment drawing. The [Blickle 467159 data sheet](https://groupe-mb.scene7.com/is/content/groupemb/ft_BLIC_HTH_80X40_20_40K) supports Ø80 × 40, Ø20 bore, 0.60 kg, 350 kg at 4 km/h and 875 kg static. Neither rating establishes impact resistance. G46's stored static-case reaction and energy give 4.94 kN factored average at 0.5 compression, before unknown peak and loss of retention.
