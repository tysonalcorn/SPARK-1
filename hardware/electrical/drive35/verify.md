# Reproduction, evidence and limitations

All contents here are original text, offline calculations, local CAD queries and derived numeric tables. MIT applies to original work only. Source URLs identify manufacturer or distributor facts. No vendor CAD, diagrams, downloaded manuals, firmware, audio or customer data are redistributed. The four earlier ZIP studies and two S33 files are external review inputs, not publication prerequisites for the arithmetic replay.

## Arithmetic replay

Run Python 3.11+ from the public repository root with a fresh destination outside the repository. Nothing here opens a port or commands a device. The first command reuses the 48 mass anchors in basis.csv and the 17 leg definitions in timing.csv. The next commands use the reference geometry summary for assertions, then check the aggregates.

```sh
D=hardware/electrical/drive35
python3 -B "$D/study.py" ../review_numbers
cp "$D/gauges.csv" ../review_numbers/
python3 -B "$D/decision.py" ../review_numbers
python3 -B "$D/progression.py" ../review_numbers
for f in ../review_numbers/*.csv
do
    cmp "$f" "$D/$(basename "$f")" || exit 1
done
```

To regenerate the input tables too, provide the exact EE34, G35 and G36 ZIPs to the first command, in that order. Integrity checks pin the content in the script. R35 corrections affect the overlay but not the duration or mass inputs. For the separate geometry replay use CadQuery 2.7.0 and NumPy, with environment variables pointing to the exact G35 and L10-F reviewed ZIPs and S33 reference folder containing Frame.zip and parts.csv. The script checks file digests, both camera screw removals, overlay count and extraction context. Kernel versions may change distance rounding.

```sh
python3 -B "$D/study.py" ../review_inputs "$EE34" "$G35" "$G36"
python3 -B "$D/gauges.py" "$G35" "$L10" "$S33" ../review_fit
```

If the canonical register changes, review the root BOM and procurement file digests in study.py and reconcile the changed rows before updating the anchors. Never refresh root checksums from a partial study. The canonical check is against the 193-group snapshot used for this work.

## What each result means

- [basis.csv](basis.csv) and [mass.csv](mass.csv) cover all 48 dual-scanner cassette cases from the earlier corrected study. Remove exactly 4.5 kg of battery, add one actual alternate pack, 41.7953 g G36 delta, 169.644 g L11 partial, manufacturer module masses and design allowances. Carrier addition 0.25–0.55 kg, brake mounts 0.7–1.6 kg, controls 0.5–1.5 kg and dump mounting 0.3 kg are sensitivities. No deletion credit for old allowances, omitted clamps, power boxes or previously budgeted brakes pending a weighed replacement ledger. Thus 76.425–92.384 kg for N20 is a planning range, not a finished weight. The inherited frame, drive, restraint, service docking and arm design remain open.
- [bus.csv](bus.csv) solves I(E−IR)=P on the high-voltage branch. The old paired motion allowance scales as 85 × kg / 64.33761744. Movement adds 9 W electronics, the 116 W prior upper load plus 1.3/0.85 W second scanner and 5 W interface challenge plus the L11 sensitivity, plus 14 W contactors, 6 W diagnostics and 55 W brake coils. The 24 V subsystem uses 90% conversion. A stationary interaction releases no drive brakes and uses the earlier 117.889 W arm estimate at bus input, pending real bus, stall and regeneration curves. This invalidates any claim of a bounded simultaneous arm peak. At 42 V, loss of exclusion can violate the 38 V target even if the BMS does not trip.
- [traction.csv](traction.csv) uses F = mg(rolling coefficient + grade) + ma + extra load. Level 0.02 and drag 0.08 have no grade. Slope uses 0.04 and 5% grade. Scrub uses 0.08, 5% and 30 N more. Acceleration 0.15 m/s², 60:40 load split, 0.15 m/s except scrub at 0.10. Effective output torque per amp is 75% of 10.63/5.9. Pair terminal demand is mechanical power / 0.83 plus 12 W assumed excitation and 0.5, 1.5 or 3 W/A² times summed current squares. No winding impedance or minimum efficiency is inferred. Heavy-case scrub reaches 140.90 W in the highest loss screen and ~5.03 A estimated heavy wheel current. The 150 W transient allocation has no hardware guarantee. Record low-speed maps, traction and torque conventions before choosing a duty profile.
- [legs.csv](legs.csv) expands the smallest and largest mass cases. [mission.csv](mission.csv) tests per-start 60%, 75% and 85% usable energy fractions with an additional 20% protected reserve. [stress.csv](stress.csv) varies voltage, resistance and scrub time. [routes.csv](routes.csv) includes G36 travel corrected for the R36 length or already-covered travel, never both for the same crossing. [route_example.csv](route_example.csv) lists the complete adverse phases for the heaviest N20 case. [targets.csv](targets.csv) inverts the 576 Wh cap into provisional rolling targets. [progress_phases.csv](progress_phases.csv) is a separate scope with all data exported at the end and one 30-minute delay reserved against the worst start. 10 minutes of cold service is an assumption, excluding failed support, access or recovery. Exposure is conditional on suitable service points and qualified personnel. The sequencing does not prove any physical maneuver.
- [gauges.csv](gauges.csv) counts neighbours tested, including broad-phase rejections. [pairs.csv](pairs.csv) lists contacts and overlaps only. Reported nearest distances are capped at 100 mm and computed between study envelopes and existing solids. Assumed axis-aligned envelopes are not connector sweeps. Grid rows are candidates from a 10 mm search in a 165 mm radius cylinder, not every possible pose. No old clearance statistic is copied as a release.
- Zero in the release field means no authorization. Maintain physical holds on battery and charger, mobile chassis, brake and suspension, arm gravity arrest, E-stop timing, controller faults, thermal limits, inspection access, optical privacy and host consent. A one-room lab demonstration cannot substitute for a multi-floor test. Independent audit comes first, followed only if separately authorized by inert proof tooling, low-energy emulators, isolated restrained subsystem testing and an authorized mock course. No real site or live host is part of this study.

## Current interface changes

- The tray and rear scanner span 630 mm. At 60 mm/s the new door crossing is (2 × √(900² + 100²) + 630 + 100)/60 seconds. Replace the old length contribution once inside 96.3642 s to obtain 96.7809 s per full route. If the earlier 60 s approach and departure budgets exclude elevator threshold traversal, add (630 + 100)/60 s for each entry and each exit. The included row adds nothing. The crossing and full-route rows are alternatives with these elevator increments. Progression uses full routes and both increments, with the +4 kg allowance and lift count [0,1,0,1,1] for five starts. No duplicate threshold time within full routes. Recompute each increment from actual unique path coverage before planning field use.
- The independent G36 case at 87.814 kg and 70% drive loading required 15.519 N·m before total drag and 16.246 N·m after it. Its previous 238.545 W demand already exceeded the 234.209 W supply screen before losses. Do not carry the old supply limit into a distinct 48 V architecture. Here mass and drag are applied again to EE35 hardware. [mass_challenge.csv](mass_challenge.csv) carries 0 and 4 kg increments. Torque failures are independent of the improved electrical budget.
- L11 adds the reported partial mass only. Remote muxing and wire allowances must still be weighed. The [3415](https://www.pololu.com/product/3415) ×7 and [3692](https://www.pololu.com/product/3692) ×8 child loads are 20 and 25 mA typical, respectively, with 40 mA peaks each. Budget 15 × 40 mA × 5 V / 0.85 = 3.529 W additional on the regulated island. This is conservative if some sensing is already in the upper figure. Keep independent, physically protected power and address-isolated data per sensor group. Require fault containment, stuck-bus detection, time alignment and no safety credit for optical arrays. This study does not apply L11 mounting hardware to the partial geometry replay.
- The L11 comparison owns SENS-06 and SENS-07. The $147.77 and $102.64 board references are already inside its $255.05 including fasteners. No EE35 addition or duplicate EE34 unit cost. Resolve E-DOWN as superseded and count only unique sensors if selected.
