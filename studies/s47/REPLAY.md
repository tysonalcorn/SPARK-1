# Reading and repeating S47

**Geometry and estimates only.** All dimensions in mm. X forward, −Y arm side, Z height above the reference floor. Fixed 90 mm shoulder, long two-link chain, unchanged crown/iris, L25 service panels, stationary L24 support and no qualified arrest. Terms like install, route and service refer to CAD sequences on independently supported parts. A zero Boolean volume is neither a minimum separation nor an approval.

## Find an exact body

Read [the four configurations](README.md) first. Each complete results ZIP contains a single assembly.brep plus order.txt with one unique stable ID per solid in traversal order. The order differs between configurations. Never substitute by row number. Native files retain all analytical references. Import **one** complete model or open matching neutral modules preserving the same origin. In a working copy with Python 3.12, CadQuery 2.7 and NumPy, from studies/s47:

    python3 -B -c "from common import *; d=load((out/'S47-lower-study.zip').read_bytes()); print(len(d),bbox(d['LC47_cap']))"

* The six narrow- prefixed STEP files in exchange and [primary indices](results/narrow-exchange.csv) describe row 1. Six unprefixed core and skin files and [wide indices](results/exchange.csv) describe row 3. Groups are spatial and cosmetic splits. They do not imply removable assemblies. All 2,111 and 2,160 corresponding bodies were read back as valid. Maximum observed volume difference relative to native is 0.0000112.
* [Tray and roller subset](exchange/T8-bridge-trial.step) has 54 components of row 2. [52 V subset](exchange/D52-trial.step) has 44 components of row 4. Each has a matching ID and error CSV in results with suffix -exchange.csv. These include both new and replaced bodies. Do not stack them on the original STEP. Use the complete native files above. The 52 V route retires the 32 D rows of parts/cart_mass.csv before insertion.
* R50-test and EE48-rejected are failed studies. Station, S47-recovery, bridge-test, EE48-moved-key, EE48-cover and side-release-study are intermediate geometry. The [side prism screen](results/side-restudy.csv) is conditional on removals listed in travel.py and excludes flexible harness behavior.

## Reproduce

The manifest is external to the archive. Verify path, byte count and SHA-256 before opening. Keep an untouched copy. Running the source regenerates tables or shapes in place. Geometry, order and numbers are the test, since ZIP timestamps, Open Cascade serialization, triangle order and STEP headers can change. The small subdirectories retain evidence and separate input contracts for specific subsystem reviews. They are not additional vehicle BOM entries. No network connection, purchased software, vendor binaries or physical device are required for the main geometric review with the dependencies already installed.

    python3 -B audit.py
    python3 -B base47.py
    python3 -B skin47.py
    python3 -B assembly.py
    python3 -B check.py
    python3 -B exchange.py --write
    python3 -B narrow.py --check --export
    python3 -B recovery.py --seed
    python3 -B recovery.py
    python3 -B side.py
    python3 -B travel.py
    python3 -B insertion.py
    python3 -B shift.py
    python3 -B recheck.py
    python3 -B overlays.py
    python3 -B shadow.py
    python3 -B budget.py --envelope
    python3 -B sensitivity.py
    python3 -B screen.py
    python3 -B park.py
    python3 -B audit.py

Keep the supplied parts sources, results and ledger intermediate tables available. Main visual checks include 563 and 555 changed-body comparisons. The positive-volume reporting threshold in common.verify is 0.001 mm³. Broad phase boxes only discard distant pairs. Unchanged inherited pairs have not all been retested. The audit rechecks table assertions, ID inventories, mesh hashes, edge incidence, orientation-dependent machine bounds and unreleased flags. It does not replace reimport or continuous mechanism checks.

## Manufacturing inputs held for review

[Print index](print/index.csv) lists one part per candidate plate and **four mutually scoped lists**. Sum only the appropriate branch. The last two revised rear returns are a change to the 630 lower study, not extra prints for a vehicle already fitted with the old ones. These are changes and fit articles only, not all printer parts in a complete robot.

| Configuration | Plates | Hours | Material including supports, g | Support tracking, g |
|---|---:|---:|---:|---:|
| Primary | 11 | 32.32 | 1108.14 | 83.02 |
| Lower study only, rear pair | 2 | 4.48 | 128.65 | 36.10 |
| Wide 48 V | 12 | 79.04 | 2619.72 | 771.53 |
| Wide 52 V | 12 | 79.34 | 2622.25 | 775.05 |

Each archive named in the index contains upright or otherwise transformed binary STL **in the recorded orientation**. Do not rotate twice. Mesh watertight edge test, offline Creator 5 Pro 0.4 T0 PETG, 240 °C first, 235 °C later, 85 °C bed, automatic supports as recorded. Six larger shells originally cost 5870.19 g in the first orientations. The alternate six drop to 1481.27 g. Use only the indexed set. Total filament includes support and brim. Support XY estimates are approximate and are not installed mass. Minimum modeled XY edge gap after allowance is 12.48 mm across the alternatives. Slicer output cannot establish bed adhesion, insert retention, impact or tool clearance. No G-code is supplied.

The [profile list](print/profiles.csv) pins the source inputs for OrcaSlicer 2.5.4. Offline study scripts depend on a separate Linux environment with matching executable and profiles arranged as profile-N.json and squashfs-root, verified in the source. They do not connect to a printer. Verify material and tool mapping on a separate profile before any future approved coupon program. Fit work would progress from detached inserts, throat, cuff seam, shell return and opening gauges to a separately restrained subassembly, only after review.

## Views and evidence

Original geometry only. [Arm side and rear](illustration/S47-profile.png) and [wider side and rear](illustration/S47-wide-profile.png) share a common scale with the corresponding front comparisons. The CAD renders use a 1.45 m vertical orthographic field. Recreate trusted local caches using render_cache.py with its default arguments in a disposable copy. Never load a cache from another source. Render with Blender 4.3.2 in background mode.

    python3 -B render_cache.py
    S47_ALT=1 blender -b -t 4 -P studio.py -- 16 2400 skin,frame,side,rear
    blender -b -t 4 -P studio.py -- 16 2400 skin,frame,side,rear
    python3 -B sheets.py ../../work/frames

sheets.py preserves existing images, so use a blank illustration directory in that copy. The issued PDF also uses installation diagrams generated with depth.cpp and views.py, Pillow, ReportLab and the local fonts specified in book.py. No distributor CAD, embedded slicer profiles or executable machine files are intended for release. Preserve third-party rights to referenced products. All source links, part options and prices are reference data subject to confirmation.

### Independent replay requests

1. Attempt sideways removal with real connection ends, overtravel, seat and rail tools represented. Challenge each T8 seam, corner fastener, shoe shoulder and independent support at the first unsupported millimeter.
2. Trace roller ejection around the Ø44 and Ø31.3 stops after one fastener or common cheek failure. Bound load redistribution and rebound after the 2 mm gap. No stability credit for retention alone.
3. Verify reservation D24, all four thermal interfaces, lead disconnection, supported cold extraction, both channels and suppression of nonessential loads. Include per-wheel mass, asymmetry, simultaneous starts, lost contact, yaw and heat.
4. Inspect arm clocking and the parked lead. Prove a separate hard arrest under power loss before future motion. Reconcile the collar captive sleeve transitions and shoulder assembly sequence with actual bearings, tools, wire and guard thickness.

## Evidence lineage

These are SHA-256 pins for independent upstream comparison. No previous repository history is needed for the integrated model. Research data may supersede baseline dimensions only after a separate review.

* G47 b74b5a1e2d95667f8cac7e171d08bb09d81f93a345d957371547123f280e2915
* EE47 cb3734baf25949587e046c03c0b27e0b5b336dd5626fc36b0fca8c5243dd5e6a
* EE48 47e443690fbf4b4bb3b1bf93bdedaec45ce0e0011642b6ffd0aaafae6e4b024c
* L25 c9224718bc0c01d5d289600bf1af2fe98c289028e1e92da3034459105b56c1b5
* R50 a0cbad070285a627ffd648626fef8caf9a998bbb62a610cd72585438ccf442eb
* R51 1cc34a65d643a796a43cea411bfc0795bbfdaef7f9700b52de2d55f5d8026708
* L26 external notice only 7d1bb62c1a44c6207f0751673f6c6c3741521061a3f6338edd687060966f9e60

