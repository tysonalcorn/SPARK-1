# SPARK-1 · L23 | Head, guard and cable integration

**Review verdict.** Keep the complete system unpowered and unloaded. The fixed tabletop assembly is the useful next candidate for independent scrutiny. It also needs an anchored, independently restrained support. The vehicle is not approved for fabrication, lifting, travel, brake operation or sensing. No item was bought or physically tested.

![Matched exterior and cutaway](SPARK-1-L23-S45.png)

## Which model to open

| File | Scope |
|---|---|
| [Integrated S45/G44/L23](draft.zip) | 2,013 solids including the actual revised ledges, long arm, fixed tray, service loop and W45 caster studies. This is the latest comparison. |
| [Fixed bench](bench.zip) | 650 solids on six fixed posts. [Rear cable volumes](rear.step) are separate. |
| [New guard STEP](kit.step) | Four overlapping printed quadrants, four aluminum standoffs, eight recessed radial M4s. [Source](neck.py) and [oriented review meshes](oriented.zip) included. |
| [Crown and guard finish STEP](finish.step) | Ninety-two paint regions of the real geometry. Surface partitions add no structural thickness or inventory. |
| [Earlier host comparison](joint.zip) | 1,912 S44/L23 solids. The [S44 plate](SPARK-1-L23-Assembly.png) retains the visible retrieval loop. [Cover-only comparison](combination.zip) changes just that S44 carrier. |
| [Rejected brake gauges](rejected-100.step) | Illustrative inversely mounted size 100 boundary trial. Never add this overlapping study to the installed assembly. |

Each assembly ZIP holds assembly.brep in order.txt order. Use [core.py](core.py) and unpack('draft') from this directory. Dimensions are in mm. The table uses the vehicle coordinate system for easy comparison. +X is forward, Z is up, and Y points toward the side opposite the parked arm. All views are CPU Cycles renders of CAD tessellations. The simulated lamp appearance is illustrative.

## Exterior and interface decision

The approved S04 and S09 direction calls for a warm ivory shell, strongly tapered orange and navy crown sectors, a continuous amber eye around a real dark pupil, small circular auxiliary lights, the narrow eyebrow, a dark neck and a flexible capped mast. The L23 [paint masks](masks.csv) start the upper navy sector at 33° instead of 38°, add a narrow forward orange stripe and widen the upper orange sectors. The actual 56 emitter positions, opal ring, isolating baffle, camera, physical shutter, indication hardware and two-axis eye retain their L22 locations. The auxiliary lamp is separate from the camera. Exterior acceptance is still open.

The neck replaces a straight Ø315.8 mm drum with a Ø299 mm foot, Ø243 mm waist and Ø274.4 mm crest. This achieves a **23% narrower waist** while the rigid barrier increases from 80 to 84.4 mm in height. The S45 body ledges cover the lower part of the transition. The mechanism still looks taller than the S09 neck. No claim that narrowing it has qualified pinch protection. The crown plane remains at Z980.7 and the top of the mast reaches about Z1,219. Do not interpret that as a 1,219 mm shell height plus an additional mast.

**Visibility audit.** [Every root is indexed](S45-visibility.csv). The two hidden analysis items are 1654-D24_exclusion and 1704-S25_dummy. Casters, actuator packages, mounts, brackets, the parked physical tether and the tilt restraint remain represented. The cutaway hides cover layers and selected covers' screws in place. Colored connector and rotary lead volumes are additional routing checks. No unmodeled brake, release electronics or finished harness is implied.

![Guard, crown and tabletop](SPARK-1-L23-Head.png)

![Independent eye and guard detail](SPARK-1-L23-Detail.png)

![Cable route](SPARK-1-L23-Route.png)

## Handoff

* [Assembly, inspection and safety](SERVICE.md) covers the print checks, screw stack, connector order, withdrawal restrictions and physical gates.
* [Support, rotation and electrical results](POWER.md) gives the bearing and brake limits, holding sensitivity, mission failures and required evidence.
* [Geometry ledger](centres.csv) replaces all 710 prior head rows once. The 658-row geometry weighs 4.654805 kg. Our middle provision for the upper hardware reaches 5.583805 kg before a compatible brake, plus 0.20 kg remote. These provisions are sensitivities.
* [S45 integration cases](integration.csv) replace the old contingency explicitly. [Purchase and build changes](delta.csv) are review deltas only. Keep the system BOM unchanged.
* [Reproduction and provenance](REPLAY.md) records exact inputs. The original work is intended for MIT review. No supplier drawing, commercial CAD, historical repository, license change or public push is part of this submission.
