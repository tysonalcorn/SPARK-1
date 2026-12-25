# K10 • Parked neck rails

**Design hold.** Use only as a digital comparison with the isolated, fully supported L9 head. Independent restraint in both directions, a loose-part trap and torque reaction are required before any access. No fixture, installation, fabrication, lifting, motion or power release. The four B2 stays still block yaw. The new rails do not arrest a failed post connection.

## Integration

Apply [register.csv](register.csv) to the 2,098 occurrences from [L9](../../l9/model.py). Remove only U24_neck-1 and U24_neck1. Insert the two matching [K10.zip](K10.zip) solids in parts.txt order, already in world mm. Keep the six lower M5 anchors, four upper M8 with relieved washers, four M5 backups, deck and all covers. No exterior or tool-side datum changes. This check isolates the neck change. Combine other studies by ID separately.

The two one-piece rails keep the 36 × 292 × 10 envelope, with a 28 × 224 opening, R6 corners and two 4 mm ribs. The original pilot outside diameter stays 10.6. Each now includes a 0.20 root fillet, a 0.25 top break and the continuation of the M8 × 1.25 tap through the integral boss. M5 × 0.8 backups remain in the full pad. Both taps use major-diameter envelopes with 0.35 entry and 0.25 exit relief. These are not drill diameters. Lower clearance holes increase from 5.4 to 5.7. Preserve the Ø10 × 3.5 counterbores.

[42CrMo4 +QT data](https://siderticino.it/en/steel-datasheets/42crmo4/) support a 45 mm round blank comparison with reference diameter over 40 to 100, Rm 900–1100 MPa, yield 650 MPa, E 210 GPa and density 7.85 g/cm³. Require actual through properties, traceable heat treatment, flatness after asymmetric machining, final coating dimensions and steel/aluminum corrosion controls. Two modeled rails weigh **633.045 g**, adding **184.181 g** at the frame versus assumed 2.70 g/cm³ original aluminum. This excludes thread form, finishes and fastener grade variation. Solid steel versions of the unmodified rails would total 1,305.03 g.

## Engagement, contact and tools

The [640 endpoint cases](threads.csv) intersect the full thread intervals, excluding the last 0.50 of rail. Dimensions are imposed inspection challenges. Deck 8, rail 10, M8 boss 4.5 and M8 relieved washer 1.6 are nominal. Broad ranges allow ±0.10 on machined heights, ±0.20 on washer, ±0.42 or ±0.35 on respective M8/M5 screw lengths, two incomplete tip pitches and up to 6 mm imperfect thread beneath the head. Screening narrows these to ±0.05, ±0.05, ±0.15, 1.25 pitches and 4.5 mm. Both allow 0.50 entry loss.

| Minimum, mm | Broad M8 | Screened M8 | Broad M5 | Screened M5 |
|---|---:|---:|---:|---:|
| Thread including boss | 9.080 | 10.5375 | 5.450 | 6.300 |
| Full pad alone | 5.180 | 6.5875 | 5.450 | 6.300 |
| Tip above underside | 0.780 | 1.300 | 1.450 | 1.750 |

[Bossard](https://assets.eu.ctfassets.net/0vp0u5uh75zd/3wPlDC2XQOYT3XOdwCk6lz/9a9282ffd29746a7a7f6b0149509f1cf/052_Length_engaged_thread_Fastening_EN_01_2025.pdf) lists 42CrMo4 above 800 MPa, class 12.9 coarse threads, 1.0d empirical and 1.2d theoretical. The conservative M8 comparison is 9.6. **Only the screened case with pilot credit clears it under worst endpoints.** The table assumes enough wall and 6g/6H. M5 is outside its range. Verify with measured profiles, full thread gauges and destructive section/pullout tests on representative restrained coupons. Check jamming above 1.5d. Do not infer a torque setting.

- [429 nearby pairs](joints.csv) include 38 involving the two new rails. None exceeded 0.00001 mm³ common volume. [220 access cases](access.csv) reproduce all L9 expectations, including blocked closed doors and wrong-direction swings. Maintain [L9 sequence and tooling holds](../../l9/access.md).
- [80 pilot probes](pilots.csv) use actual asymmetric deck seats. Minus X has Ø11.90 and an obround at +Y with 0.8 additional travel each way. Plus X has Ø12.50. All four clear ±0.35 cardinal offsets. A 0.55 lateral shift hits the minus-X fillets. [Worst radial budget](fits.csv) uses seat diameter −0.05, boss +0.05, root radius 0.22, datum 0.08, runout 0.03, elastic drift 0.03, differential expansion 12 ppm/K over 20 K and 0.02° in-plane yaw. Minimum root margin **0.151** and axial roof gap **0.80**. The 0.12 datum, 0.05 runout, 0.05 drift, 30 K and 0.04° challenge exhausts margin. Require common-datum inspection under load and temperature. Do not count on frictionless alignment or shear transfer before contact.
- [Lower tools](anchors.csv) check Ø8 × 85 against each local anchor and rail. All six later approaches strike the deck. Nominal shank and head offsets of 0.24 pass and 0.40 foul. Confirm actual heads and retain tools before covering. [Post checks](roots.csv) find a continuous ideal annulus to Ø7 but missing sectors by Ø8 over 9.48 of the nominal 9.5 lower overlap. Post strength, remaining effective thread, shank shoulder, torque and extrusion tolerances remain open.
- [Separate S32](s32.csv) checks 20 interface solids against same-side rails on each support, with −560 Z for Bench. All 40 clear volumetrically. No support capacity or complete-stand fit inferred.

## Single losses and qualification

[Reactions](reactions.csv) reuse the [L9 effective cases](../../l9/restraint/README.md). A 5.2 kg head bears on the M8 set at Z875 without backup credit. The lower Z865 calculation includes both rails lumped at (0,0,870). Solve rigid plane equilibrium at every direction, omitting one screw per group. Exceptional ±4.5g vertical plus 4.5g horizontal applies only to a separately contained comparison. Worst individual uplift reaches 346.06 N upper and 239.41 N lower before an assumed 2× prying factor. No combined-failure or joint stiffness credit.

[Thread screens](stress.csv) compare half-cylinder shear and a one- or two-pitch pressure model. Assume screw flank radial force F tan(30°), uniform over the inside cylinder, 4.125/5.275 mm inner/outer radii and full axial force on the annulus. Lamé bore hoop stress plus axial and radial stress gives 55 MPa equivalent for the one-pitch 692.13 N case. A hypothetical 10 kN preload raises that to **850 MPa**, exceeding the 650 MPa comparison. It omits partial first turns, tool torsion, root stress concentration, fatigue and the thinner mouth. No preload window is established.

[Strip sensitivity](strip.csv) uses FL³/(3EI) for an illustrative 12 × 6.45 local pad over 13 and for 7.8 × 9.95 total ribs over 263 after loss of the lone +Y lower anchor. The second deliberately routes the entire upper challenge to one unsupported end. Even the touch case predicts **3.68 mm** drift. The exceptional case leaves the elastic range. These are alternative load paths, not predictions of actual load redistribution. Require independent end support and a secondary catch before investigating any loss.

On a future contained dummy, measure clamp force, joint opening, six-axis slip, boss strain and deck drift while applying the separate gravity, touch, loss and thermal challenges. Reject opening, progressive slip, drift above the 0.03 allowance, permanent set, thread damage, cracking, loosened hardware or contact with the optical and guard envelopes. Establish preload and retention after cycling, corrosive exposure and disassembly. Use a separate qualified fixture for any destructive or exceptional test. No access until independent review resolves post and catch loads.

## Sourcing and replay

[BOM.csv](BOM.csv) follows the public 712-line register. K01 replaces S30-N01. Carry S30-N02 and S30-N04 once. K05 accounts for L9-N05 only when absent. K03 is an alternative to S30-N03, never additive. The [USA Holo-Krome candidate](https://www.aspenfasteners.com/m8-1-25-x-18mm-iso-7380-1-metric-button-head-hex-socket-cap-screws-holo-krome-class-12-9-steel-black-oxide/) matches the outer gauge Ø14 × 4.4 and AF5 but changes grade to 12.9. The 2.6 recess is 0.2 shallower than the model. Resolve the listing's conflicting full-length and partial-thread fields, reduced button capacity, tip form and washer relief before selection. The USD 247.40 comparison covers one 400-piece box. K06 is an optional metal coupon comparison only. Do not rely on a curing adhesive to capture loose hardware.

Run in a scratch copy using [L9 dependencies](../../l9/replay.md). Supply the separate public S32 checkout for the optional support comparison. Omitting the argument skips that table.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -Bu rails.py /path/to/S32
python3 -Bu support.py
python3 -Bu screen.py
```
