# T8 • Removable keeper for the three-bar badge

**Inert fixture review only.** Keep the robot closed, independently supported and locked against all motion, with all power and capture devices isolated. No lifting, service, fabrication or operation is authorized. The blind panel stays fixed. There is no access to the camera or rotary joint here.

The tool catches all four existing screw heads before the last threads disengage. A bolt then retains both moving tabs through extraction and reseating. The [12 offboard pieces](tool.csv) weigh an estimated **97.994 g**. The tool and badge together are about 107.55 g. No added moving mass. Support the tool independently in an enclosed catch. Never carry the head by this fixture.

## Measurement sequence on a future enclosed replica

Local U points out at +46° from +X, V is +136° and W equals Z less 1040.7 mm. U167 is the closed joint. U172 is the outer bearing seat. The tool requires measured travel and a separate holder that reacts torque, constrains gate travel and captures the nut and bolt. That equipment and proof loads remain unresolved.

| State | Witness before advancing |
|---|---|
| Open | Confirm the 2 mm barrier is intact. The core clears the bars. Align two captive M2 × 10 pickups at V±13.5, W0 with their tips withdrawn. Confirm both seat independently, nominal 2.8 mm engagement. The four diagonal driver holes reach the badge screws. |
| Caught | Lift all four screws diagonally to **1.60 ±0.05 mm** above their seats. Require at least one full 0.4 mm thread pitch still engaged at every corner. Rotate the gate +15° about U. Verify material under each head before final disengagement. |
| Park | With cover still seated, verify all four threads free. Shift the gate +4.25 mm. Pass M3 × 55 upward through three fixed guides and both tabs at U196.10. Require locknut engagement, both witnesses, and all four tips retracted. Nominal screw lift 5.50 to 6.40 for 2 mm heads. CAD park uses 5.60. |
| Out and back | Maintain lock and both pickups throughout straight travel to +100 and back to full seating. Only then remove the contained lock, slide inward still caught and verify four positive thread starts before rotating open. Preserve support and pickups until retention checks pass. Never force a start or rely on turn count. |

## Tolerance screen

A 0.70 mm steel gate at U172.55–173.25 and a 0.40 mm front retaining lip reduce the necessary lift. Gross engagement at capture rises from 0.60 to **1.40 mm**. [All 1,024 corners](tolerances.csv) use proposed inspection limits, including measurement error. Values in mm.

- Require measured screw length 7.90–8.00, cover 4.95–5.05, insert mouth recession 0–0.05, and total incomplete threads at both ends no more than 0.60. Minimum usable overlap is 7.90 − 5.05 − 0.05 − 1.65 − 0.60 = **0.55 mm**, or 1.375 pitches. A 0.80 loss leaves just 0.35 mm and fails. Verify with sectioned representative threads and a transparent travel coupon. This handoff applies without pulling load on the last thread.
- Allow bearing height 1.20–1.30 above seat and ±0.05 further loaded shift, well roof 8.35–8.45, physical head 1.86–2.00 screened conservatively to 1.80, retained rise 3.75–4.50. Worst rotation clearance 0.20, locked setback 1.85, shank still guided 1.25 and free axial range 0.50. Reject loaded setback below 1.50 or guidance below 1.00. Measure actual rise and 14.00–15.35° angular window. A centered smooth pin alone cannot guarantee either.
- Total transverse badge error at most 0.30 leaves 0.25 radial seat clearance. Independently limit screw-to-hole error to 0.15. Prove underhead fillet, gate slot capture and actual thread starts. Gauge all six straight 1.5 mm hex drivers within Ø2.10. The 2.5 mm lock driver and 5.5 mm nut socket require external access within Ø10.

## Tool bill and release limits

| Qty | Candidate and check |
|---:|---|
| 1 each | 6061-T6 core, body and lid. Separate machined [17-4 PH keeper](https://www.atimaterials.com/Products/Documents/datasheets/stainless-specialty-steel/precipitationhardening/ati_17-4_tds_en_v2.pdf) with integral tabs, Ø4.72 open entries and 2.64 wide arc slots at radius 17.2. Gauge flatness and burrs after finishing. No printed load fixture. |
| 2 | [M2 × 10 pickups](https://accu-components.com/us/metric-cap-head-screws/3794-SSCF-M2-10-A2) captured in body wells before lid closure. Verify independent withdrawal and seating. |
| 4 | [M2.5 × 12 ties](https://accu-components.com/us/metric-cap-head-screws/3807-SSCF-M2-5-12-A2) secure the lid and core. Check 3.6 gross engagement, 4.2 blind depth and thin 0.45 pocket floor. Require flat-bottom thread milling or equivalent depth control. |
| 1 each | [M3 × 55 lock bolt](https://accu-components.com/us/metric-cap-head-screws/10638-SSC-M3-55-A2) and [M3 locking nut](https://accu-components.com/us/hexagon-nylon-locking-nuts/7944-HNN-M3-A2). Verify minor diameter, free shank, nylon engagement, captive handling and replacement limits. |
| installed | Four [M2 × 8 black caps](https://accu-components.com/us/metric-cap-head-screws/152178-SSCF-M2-8-A2-BL), Ø3.62–3.80 heads, and six [M2 × 3 inserts](https://cnckitchen.store/products/heat-set-insert-m2-x-3-100-pieces) remain in the head bill. The above acceptance windows require actual measurements. |

As a flex sensitivity only, one 1 × 0.70 mm strip with a 15 mm free span and 196 GPa modulus gives 4FL³/(Ebt³) = 0.201 mm per newton. Even 0.25 N on that idealized cantilever consumes the shift budget. It does not predict curved gate stiffness. Require independent holder and load reaction. Prove fixture ratings, operator forces, actual deflection, torque, insert creep, offset reversal, one failed pickup, mislocking and fragment containment before review. Stop on any released part, rubbing tip, chipped guard, failed witness or lost support.

## Replay

From this directory in a scratch copy with CadQuery 2.7.0 run `python3 -B keeper.py` then `python3 -B verify.py`. The scripts overwrite generated results. [T8.zip](T8.zip) pairs ordered IDs with world BRep solids. Use one pose plus receiver. Each pose includes the ten badge members. Tool alone omits them. Do not add duplicate installed parts.

[482 comparisons](clearance.csv) matched, including 76 required obstructions. The four unretracted tips each interfere by 1.195485 mm³ at 1 mm separation and 0.30 lateral offset. Retraction clears. Tests include sector sweeps, 32 wrong lock attempts, driver access and rigid axial envelopes. None of 1,257 retained S30 body bounds met those envelopes. These checks exclude hand space, proof loads, real thread geometry, flex and motion.
