# L26 / Audit and replay

The study uses original SPARK-1 engineering and simplified dimension gauges constructed here. No copied commercial CAD, manuals, electronic footprints, firmware, private history or site data are required. No repository or license change is included. Source facts are attributed in STOP.md, LINK.md and SERVICE.md. This is a digital review snapshot only.

## Exact sources

| Item | SHA-256 |
|---|---|
| Reviewed L25 original archive, 111 files | c9224718bc0c01d5d289600bf1af2fe98c289028e1e92da3034459105b56c1b5 |
| S47 station, stored here as S47.zip | 184c4d9564b3ee2c7115490817a7ab06fb31b2762bebeecdec934b03ab9a967b |
| Full S47 result, f-S47.zip | 79ee82f16f1b1c6697299daa90d7ad1ac0183cff4010c59b47186c3f9df7f048 |
| Narrow S47 result, f-S47-narrow.zip | cee35dbf8cc1a15eb372380edfa3b685b64a0a266952435e010300ee9d3e77a5 |
| Reviewed EE48 package | 47e443690fbf4b4bb3b1bf93bdedaec45ce0e0011642b6ffd0aaafae6e4b024c |
| EE48 stage context | 53149601bb6d0eaa76e14063d2aa47c66508d5fd3102d51a2123e83dc2e2666a |

The file input.csv lists the 30 baseline extracts. pins.csv verifies the prior numerical references and the three individual EE49 local snapshot digests. Treat EE49 as a cross-check on those files only. No EE49 frozen archive identity is asserted. S47-occurrences.csv is the earlier 2,138-row account used to locate the retired 44 IDs and centroids. Use the signed, loaded result tables for the host totals. The earlier EE48 drive trace is held fixed in the L26 upper rail recomputation.

## Independent replay

Compare the external manifest with each archive member before extraction. Work on a copy. Linux, CadQuery 2.7, NumPy and standard Python libraries support engineering replay. Run python3 -B verify.py --step to re-import all seven STEP kits, check the ordered archives and compare counts, result cases and actual retained STL digests. replay.log contains this run. A valid solid or printed triangle file establishes neither safe installation nor structural performance.

The case ZIPs are named BREP compounds. Use the helper function unpack from core.py with the stem, for instance unpack("stationary26"). Each archive contains order.txt and assembly.brep in matching order. All dimensions are mm. STEP review kits include overlapping mutually exclusive gauges where marked. Inspect external links as references only. No supplier file download is needed.

Rebuild the trial in a separate directory retaining the input files, final host ZIPs and signed mass tables. The optional sibling-archive scripts source.py, pins.py and cross.py show how the exact snapshots were imported at review time. Skip those three when replaying the standalone package.

    python3 -B design.py
    python3 -B fit.py
    python3 -B zones.py
    python3 -B test_access.py
    python3 -B coupler.py
    python3 -B close.py
    python3 -B finalwire.py
    python3 -B staging.py
    python3 -B axial.py
    python3 -B gear.py
    python3 -B mass.py
    python3 -B screen.py
    python3 -B energy.py
    python3 -B ee49.py
    python3 -B verify.py --step

For the source section, run python3 -B msect.py locally, then blender -b -t 3 -P section.py and python3 -B draw.py. Use only the just-generated local cache. Export SPARK-1-L26-section.svg using Inkscape into a fresh file. STEP timestamps, ZIP metadata, render samples and OCCT tessellation can differ across environments. Compare dimensions, names, volumes, classifications and study metrics.

## Test boundaries

* The initial host screen checks 55 new or changed solids against retained S47 station geometry. The linked cartridge receives its own final 714 and 630 checks. In closed.csv the 188 cases comprise 8 tabletop sleeve checks, 16 final-host sleeve checks, 136 linked assembly checks and 28 driver-cylinder checks. The only positive volume hits are the two known uncut gear-blank overlaps. The final 630 linked comparison has 2,129 bodies. The two final hosts and station have different BREP byte sequences. host-change.csv records the deltas. Altered bounding extents are below Z529. This is a nominal static review, with no qualification of all head angles, chassis poses or all internal collisions.
* Initial sleeve and tool sweeps use the station-derived cartridge. A late socket result is intentionally reported as obstructed. Final wire checks add the full 714 linked comparison with its sleeve. Witness collision comparisons use bounding rejection and positive common solid volume over 0.00001 mm³. Tangency, numerical degeneracy, internal voids, compliance and unseen connector strain require independent scrutiny. The interior points are a separate check against controller components.
* 549 gear phases, 360 ideal stop scenarios, 80 keeper challenges, 20 combined bearing cases and 672 EE49 voltage summaries are deterministic model comparisons. No powered tests or material qualification. Old panel drift and probe records are retained under the L25 prefix because the shell is unchanged. The same applies to the offline slice records. No extrapolation to unsampled poses.
