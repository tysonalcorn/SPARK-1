# R55 · S50 mass and electrical scope

Run `python3 basis.py R54_ROOT` from this directory. The replay matches all 48 S50 EE52 mass and center-of-gravity rows using the frozen G51 ledger, 56 S50 mass entries (including two complete caster allowances), 16 reused fasteners and the EE52 signed electrical changes. It also checks the fixed overlay action IDs. At two assumed 5 kg drive units with a 500 g test object, replacing the G51 rear pair saves 0.9713 kg.

| S50 rear pair | Total kg | CG height mm | Status |
|---|---:|---:|---|
| S50-A fixed, EE51 | 98.811 | 362.86 | Illustrated reference |
| EE52 fixed | 97.564 | 363.39 | 26 retired, 13 inserted, 2,332 records |
| EE52 future with L28 | 102.617 | 383.34 | Mass and power sensitivity |
| L29, EE51 | 100.356 | 371.51 | Head fit comparison |
| L29 with EE52 future provision | 100.386 | 371.55 | Arithmetic only |

The fixed overlay removes the old yaw reservation and adds no upper yaw supply. Fixed saves 1.2468 kg, future adds 0.0301 kg to its corresponding baseline. Applying fixed savings to L29 would undercount 1.2769 kg. L29 replaces the head once. Its controller, brake, thermal and cable requirements need a matched ledger and duty trace before crediting any EE52 endurance result. The late controller tray also needs its own captured transfer check.

**Lighter hardware alone leaves the failure intact.** Losing the front-right support on level ground with casters aligned puts the fixed EE52 center projection 68.07 mm outside the remaining triangle. The L29 sensitivity increases this to 69.17 mm. Across the three EE52 cases, the 6.35 mm lip and 31.75 mm gap with 0.07 drag demand 0.642–0.649 grip even before factoring, above the assumed 0.60. Prioritize independently supported trailing contact and failure arrest before further mass optimization. Static digital comparisons only. No procurement, fabrication or motion release.
