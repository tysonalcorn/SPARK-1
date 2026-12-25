# S35 · Two load paths for a removable battery

**SPARK-1 · Socially Perceptive All-Purpose Robot Kit**

**Review decision — keep the vehicle parked and the battery isolated.** The redesigned crossmembers give the cassette a second line of support during withdrawal. The geometry and structural calculations expose a remaining failure. A catch timed incorrectly can reach the protected pack, and a side snag can overcome the center support if the external foundation fails. Keep both gate screws engaged. No fabrication, lifting, charging, motion, head service, host connection or physical exchange is released.

The useful next choice is between a qualified transfer dock and a different battery architecture. A bare receiver table cannot carry this duty. Preserve the original body, tray and long arm in either case. Do not select a drive, authorize a new pack or order stock from this comparison. [Mission and power](mission.md) and [cost and assembly choices](value.md) give the consequences.

![Frame, transfer tongue and cassette positions](results/service.png)

## Configuration control

| Digital state | What changed | Limits |
|---|---|---|
| Public S30 | [Baseline CAD](../../cad/parts.csv), 2,033 bodies | Frozen. Keep its 712-line engineering register, published procurement groups and print index separate. |
| S35 parked study | [2,066 body IDs](results/seated.csv). Apply the S33 frame, G35 cartridge, L10-F sensor set, G36 vehicle update and S35 support changes in that order | The count coincides with the earlier R35 count. It is a different assembly. Remove both obsolete camera screws. Retain the S30 head, no moving head or arm study substituted. |
| S35 plus proximity study | [2,161 body IDs](results/sensor-state.csv). Seven replaced by the 102 L11 records, total change +95 | All bounds in millimetres in the same frame. Includes gauges. No sensor performance claim. |
| Forward station alternative | [16 replacements](results/staggered-ids.csv) for L11 on this model only | Compare separately. Neither bracket is installed in S30. |
| Exchange study | [STEP and BREP](results/structure.zip), [view IDs](results/views.csv), [38-body external assembly](results/anchors.step), [anchor IDs](results/anchor-ids.csv) | The 21-piece change set and the two 146-piece partial views share geometry. They are not three kits. The assembled external support replaces the two datum blocks and overlapping G36 cage geometry. Do not stack them. |

### What the structure does

The former open T-slot ribs at X = ±62 and their companion ties are replaced by two machined crossmembers on the existing Ø14 side pilot pattern. Eight extended screw gauges seat the battery runners and brackets directly. The rear receiver opposes uplift through its roof. The front saddle carries compression and the two axial M8 gauges restrain withdrawal. The removable center tongue is separate from both external side catches. The mounted changes are +455.38 g over G36 or +497.18 g over G35. [Installed and removable register](results/changes.csv) records all 20 retirements, 10 additions on the vehicle and 11 on the service assembly.

![Independent foundation, posts, anchors and side channels](results/stand.png)

Each external catch is carried through a socketed upper crossbar, four 19.05 mm tubes, four through ties, a steel sole and four separate M10 stations per side. The external anchor interface plates are **requirements on the workshop foundation**. Neither the table, attachment to the building, nor independent restraint of the vehicle is designed or rated here. The center tongue also requires a verified frame and motion restraint. Never assume zero relative motion between those systems.

### Assembly dependencies for review

1. **Bare frame first.** Establish side-pilot fit and crossmember registration with the pack absent. Check each runner and bracket screw axis before installing the upper modules. The eight bare-frame gauges do not qualify taps, thread runout, hole alignment, tolerance, strength or fastener loss. Previously failed carrier joints remain held.
2. **Separate service tooling.** The long through-ties need access before the catch rails. Eight stud projections need relief along the slide-in direction. The nominal slots clear. A 3 mm lateral error obstructs all eight. The M10 approach and wrist cylinders are geometric gauges only. The two negative-Z blocks in the CAD are interfaces to certified independent supports, not floor anchors.
3. **Parked service state.** The study assumes an unloaded tray, restrained head and arm, wheel immobilization by an external system, source disconnected with proof of isolation, insulated leads parked and the nine-piece leaf removed. The pack remains retained. The G35 loaded cassette is 5.905 kg including the 4.5 kg pack, before leads. The long center tool inserts along −X into the rear receiver. A straight Ø40 grip hits the tongue. A lower right-angle handle clears four sampled orientations. Initial crossmember engagement and external dock alignment remain separate tasks.
4. **Stop before either gate moves.** Require direct proof of both independent supports, a shielded mechanical catch reacting on the carrier outside the cells and cabling, passive bidirectional travel control, positive stop sequencing and a controlled load-transfer method. None is established. The remaining CAD positions are failure analyses. They cannot be used as a work instruction.
5. **Test design only.** On a rated, independently restrained fixture, first plan an inert instrumented dummy matching mass, CG and terminal keepouts. Inspect full-stroke support and rollback prevention, interruption, mis-sequencing, drop into each remaining catch, off-axis snag, an absent tie and a failed foundation. Reject any pack-zone entry, hidden contact, unretained position or release with support absent. Assess fatigue and deformation under measured loads before any live-pack proposal. E-stop, isolation, charger match, guarding and single-fault tests remain mandatory independent gates.

## What the calculations establish

* [CAD checks](results/checks.csv) include 141 edited or nearby bodies and 580 potential seated pairs with no positive overlap found. The exact six gate pieces clear six sampled nominal positions. Filling their cutouts produces spurious hits. A 0.081 mm lateral error still binds both real pilot interfaces. 45 of 63 challenged poses at 75 mm travel give interference. [Stand checks](results/stand-checks.csv) include 304 sensor-to-other and 140 internal candidate pairs and 35 supplemental withdrawal bounds. The full cage bounding boxes give two false alarms on the tested split sections. Neither coarse boxes nor a finite set of positions proves continuous clearance.
* [Projected support](results/support.csv) spans 406 positions and four payload conditions per load and fault. With a 20 N longitudinal and 5 N lateral challenge at 56 mm above support, the least modeled margin is 54.62 mm without the center tool and 25.97 mm without the external bench. In the latter state a 25 N lateral snag and 20 N axial force at 121 mm leave **1,211 of 1,624** cases unsupported. Both paths lost fails all guided cases. Convex projection assumes available compressive contacts with the indicated footprint. It does not solve load sharing, rebound, rolling off a deflected rail or common failure.
* [Transfer stiffness](results/service-load.csv) uses stepped beam strips and a full pull reaction on one pilot, 68 GPa elastic modulus and 0.5 mm integration. At the ±62 mm supports, heaviest load center X448.115 and 0.10 mm roof play, static sag reaches 0.518 mm. This exceeds the 0.20 mm nominal clearance to the other support. The 3× challenge reaches 1.496 kN uplift and 1.852 kN seat force. A localized 8 mm roof contact with a factor of two gives [527.6 MPa](results/contact.csv) against a provisional 120 MPa screening limit. The outer rails already showed 0.342 mm deflection against 0.30 mm adverse clearance in G36. Only 15 of 140 [registration combinations](results/registration.csv) retain all positive analytical gaps. Counts are diagnostic grids, never probabilities.
* [720 signed reaction cases](results/foundations.csv) cover both directions of two independent disturbances, one missing station, and impact loads on one side. Peak uplift is 3.383 kN at a column and 1.885 kN at a sole station. A simplified tie stretch difference reaches 0.174 mm before actual surface compliance. A minimum-norm equilibrium is one possible reaction distribution. Bolt proof comparisons, assumed thread shear areas and ideal columns cannot establish prying, joint stiffness, slip, pullout or foundation capacity. References include [6061 material data](https://www.onlinemetals.com/en/product-guide/alloy/6061) and [ISO 898-1](https://standards.iteh.ai/catalog/standards/cen/24cb4085-b59b-4927-877a-23b00bd73724/en-iso-898-1-2013). Require actual mill certification, controlled contact surfaces, approved grades, thread engagement, locking and supplier tightening data. No torque specified.
* [Stop timing](results/mistiming.csv) rejects **both** exposed rear stop concepts. The G36 side lock and S35 center spacer can occupy 73.89 and 1,749.47 mm³ respectively of the pack envelope if present during the wrong stroke interval. Nominal end restraint at 405 mm cannot compensate. [Stop sensitivity](results/stop-sensitivity.csv) also depends strongly on shank root and stopping distance. Force through the battery or a printed guard receives no credit.

## Forward view and bracket choice

The 1,440 upright targets at radius 300 mm in L11 miss an interval between samples. Independent review R36 identifies a stressed seam at ±6.292–6.410°. At 290 mm the previous study already misses 32–40 samples. The revised [pupil and angle checks](results/front-ray.csv) reproduce the issue. At ±6.35° and 300 mm the original front module misses the angular screen by 0.181° while the forward C1 target lies at 49.817 mm, below its 50 mm minimum. A [simple shift](results/front-fit.csv) improves the angle but at X185 the attached driver shafts each cut 408.56 mm³ into the tray yoke.

**Advance the staggered bracket for independent CAD review only.** Keep the outer optics at X185, Y±22 mm and the center at X185, Y0 mm, Z478. Attach to a *new* shelf pattern at X189, Y±16. Compare [the 16-body STEP](results/staggered.step) as a replacement against [the exact 16 IDs](results/staggered-ids.csv). Never redrill an existing shelf from this file. The altered mounting pattern shifts both screws off the yoke and the central wire opening. Nominal net change +0.153 g based on 1.03 g/cm³ PA12. Three wire slot gauges, 24 pupil lanes, six M2 straight approaches, 16 fitted bodies and eight local shelf material checks are clear in [the 73-case audit](results/staggered.csv). The remaining checks show why order matters. Both underside approaches hit the closed battery leaf. With the leaf off, shaft radii through 3.5 mm clear. The 4.5 mm radius still fouls. Require separate axial tool reach verification without disturbing battery retention.

At the 300 mm C1 boundary, the local stressed optical margin goes from −0.368° to +0.346°. This is a local alternative, not a complete field-of-view validation. A 290 mm target at 6.5° remains out of the challenged angle. Re-run both scanner directions and all seams, real transmitter and receiver apertures, low and overhanging obstacles, load occlusion, dust, glass, black fabric and movement latency. L11's eight downward sensors have separate holds, including the review's 3.027 mm shared floor-patch gap and −0.190 mm reverse stop example. No cliff protection, human detection or navigation performance is established.

## Reproduce the digital checks

All new work is original project work under the root [MIT license](../../LICENSE). Vendor links document comparisons. No vendor models, third-party profiles or supplier manuals are included. The study does not include application code. [Inputs](inputs.csv) lists exact hashes. The [R35 study](https://github.com/tysonalcorn/SPARK-1/tree/7637ac60ade4de3295843c39e505424480a096f1) supplies the S33, G35, L10 and EE34 input directories. G36 and L11 are separate review inputs pending clearance. The delivered tables and local consistency checks require neither supplemental package. A full replay needs both exact peer inputs. No legacy history is used.

Use Python 3.12, CadQuery 2.7, NumPy, SciPy, Pillow and DejaVu Sans. Run from the repo root. Keep assertions enabled. Set R35 to a checkout of that study. Set G36 and L11 to the respective peer **results** directories. Use a fresh output directory for a replay.

```sh
python3 -B studies/s35/check.py --cad
export OPENBLAS_NUM_THREADS=1
S="$R35/studies/s33/results"
G="$R35/studies/g35/results"
L="$R35/hardware/head/h48/l10/design"
E="$R35/hardware/electrical/survey34"
D=studies/s35
OUT="$(mktemp -d)"
python3 -B "$D/design.py" "$S" "$G" "$L" "$G36" "$OUT"
python3 -B "$D/stand.py" "$S" "$G" "$L" "$G36" "$OUT" "$L11"
python3 -B "$D/challenge.py" "$S" "$G" "$L" "$G36" "$OUT" "$L11"
python3 -B "$D/profiles.py" "$OUT"
python3 -B "$D/screen.py" "$G36" "$E" "$G" "$OUT"
python3 -B "$D/illustrate.py" "$OUT"
python3 -B "$D/check.py" "$OUT" --cad
```

B-rep ordering, image sampling and numerical formatting can vary across CAD kernel and font builds. Compare part IDs, per-view solids, volumes, contact witnesses, failed cases and locked decisions. The [canonical validation](../../tools/check.py) and [register check](../../tools/bom.py) remain separate from this study.

## Independent checks requested

1. Repeat the positive and adverse load cases with staggered contact, local bearing, real foundation and surviving fastener compliance. Find a load transfer method that cannot enter the battery envelope, even under a sequencing fault. Reject common foundations or a free slide.
2. Verify the X185 optical and X189 attachment alternative against detailed connectors, long driver path, lens masks, wire terminations, battery withdrawal, flexible guards, full steering sweeps and both nearest obstacle and floor seams. Preserve the front tray.
3. Reconstruct the route using distinct door and elevator segments. Require credible dual-drive current, thermal, grip and power-loss arrest data at the resulting weight. Keep cost comparisons excluded until a common, reviewed configuration exists.
