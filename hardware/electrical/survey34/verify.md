# Reproduction and provenance

These original MIT study files are an engineering comparison. They contain no application, customer data, copied supplier drawings or datasheet excerpts. The BREP uses the standard Open Cascade topology header. It contains original gauge solids only. Primary-source links are references and do not convey redistribution rights.

Use an isolated checkout of the public snapshot matching the pinned CAD inputs. Keep the independently reviewed original S33 results directory (Frame.zip and parts.csv), G35-reviewed.zip, SPARK-1-L10-F-candidate.zip and the procurement directory in the public 111f0800 revision available. This revision folds the six tray sites into the comparison scope. The latter must show PWR-01 quantity 1 and ME-ST01 quantity 1944. Input SHA-256 checks are embedded in the scripts. They consume data members only. The parent inventories, CAD, BOM and price-owner mappings remain unchanged. Use Python with assertions, and CadQuery 2.7.0 for geometry. Set S33, G35, L10, ORDERS to those external input paths and OUT to a fresh external working directory.

```sh
D=hardware/electrical/survey34
python3 -B "$D/audit.py" "$OUT/cost" "$ORDERS"
python3 -B "$D/bay.py" "$S33" "$OUT/fixed"
python3 -B "$D/cold.py" "$S33" "$OUT/cold"
python3 -B "$D/overlay.py" "$G35" "$L10" "$S33" "$OUT/combined"
python3 -B "$D/dispatch.py" "$OUT/combined" "$OUT/energy"
for file in "$OUT"/*/*.csv "$OUT"/fixed/review.zip
do
    cmp "$file" "$D/$(basename "$file")" || exit 1
done
```

The full energy entry point is dispatch.py. It invokes survey.py and appends the integrated profiles. To regenerate energy without CAD dependencies use the packaged study directory in place of the combined output as the first argument. For the public baseline audit alone omit the second argument after the output directory to skip S33 overlap validation. Never regenerate the full register from this delta alone.

## Scope checks

1. Reconcile the 591 Vehicle lines to a 712-row public root BOM. Exactly 83 Vehicle references, 508 open entries and 62 archived jobs. The full root occurrence map includes excluded scopes. The vehicle crosswalk contains 1,793 occurrences. Input purchases, shop allowances, spares and overlaps are separate. External S33 artifact hashes guard the corrected quantity revision.
2. The fixed geometry screen uses the public 2,033-solid CAD and the 79-solid S33 replacement package. Static interference checks against retained geometry and earlier additions are distinct from fixtures and tool volumes. A zero interference is a nominal screen, including intended touching and with no manufacturing tolerances unless specified. The fixed screen uses a 6 mm reporting cap and excludes the eight earlier B24 screw and nut details with no mass credit. It is separate from the G35/L10-F work. Cold.py is an earlier S33 transfer sensitivity. Discard it as a fixture recommendation.
3. Overlay.py checks G35, L10-F and S33 geometry and adds exactly 1.681576 kg of modeled L10 non-device geometry, 184 g K10 comparison and 150 g assumed for the additional scanner and accessories. No mass credit for 24 displaced solids or either obsolete rear camera screw. The two unchanged sensor devices were already reserved. K10 mass is a challenge only. Its geometry is outside the low-bay comparison. The 0 and 0.5 kg G35 connection cases come directly from the external ledger. Do not add a second carrier, support stand, charger or extra spare to vehicle mass. The 1,536 Wh dispatch challenge substitutes the earlier 3.591666 kg net trial for the 0.053065 kg G35 fixed increment, preserving uncertainty terms. It is not a joined fit model.
4. Compare [joined.csv](joined.csv) and [joined-pairs.csv](joined-pairs.csv). Broad-phase separations are axis-aligned, near pairs use solid distance and Boolean intersection. Swept boxes enclose pure translation. An overlap in an enlarged tool volume is a packaging rejection for that volume, not evidence of a physical collision. Zero overlap does not verify pins, tolerances, cable sweep, physical servicing, or passive support against loss of a primary path. The support-loss count is from the independent G35 input study. Public and external CAD inputs are required only for regeneration.
5. [comparison.csv](comparison.csv) covers 17 distinct profiles × 48 ledger cases. Confirm 0/48 combined delay and export, 4/48 delay-only, 48/48 scheduled upper-floor cold starts and no passing rolling power rows. The IDs share a versioned [phase sheet](mission.csv). Host export assumes no audio and four image bytes per pixel. Higher encoded size, dwell and delays must be rescreened.

Before releasing any power require an independent schematic and hazard review, destructive-rating documentation and restricted low-energy surrogate tests with calibrated instruments. Validate component placement and fastener access with inert mass. Exercise support loss and all gate failure modes without a battery. Later, only after separate approval, require specialist verification of fault interruption, inrush, thermal extremes, charger identity, capacity under duty, restraint, braking, proximity coverage and privacy. Controlled mock rooms and a mock landing precede any authorized site work. There is no release based on this comparison.
