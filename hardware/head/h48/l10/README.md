# L10-F • Fixed survey mounts and restrained head

**Digital review only. Keep equipment closed, independently supported, physically isolated and unpowered.** No build, procurement, lifting, extraction, motion, survey or recording approval. All measurements here are from CAD or explicit scenarios.

[Illustrated review](SPARK-1-L10-Review.pdf) · [Interfaces and service](service.md) · [Neck](neck/README.md) · [Cost review](procurement.md) · [Rebuild](replay.md)

| Registered body, front and rear | Visibility at the tray |
|---|---|
| ![Registered front and rear views of two low C1 scanners and a forward camera under the orange cap](plates/study-1.png) | ![Sampled visibility with a small load and with a tall block](plates/study-2.png) |

## Decision for integration

Use **two low body-fixed C1s and one forward D455** for the next fit review. Keep the amber iris, camera disc, independently steered pupil, antenna and exterior unchanged. The ring in the figure is a material color. The eye disc is open to locate the camera. Require both optics physically covered, power and data disconnected and audio muted. The four stays prevent even a small yaw. No safe motion range follows from optical headings.

**Move both scanners 34 mm farther out along X.** This is the F revision. Its [axle-centered comparison](check/short.csv) independently reproduces the L9 raised candidate using target circles centered at X−8, Y0. The 350 mm circle had 57 missed azimuths of 360 with the raised forward scanner at (+200,0,742), 61 with the lower (+230,0,637.8) candidate and 22 with two lower scanners on the initial short shelves. At 500 mm the same comparisons miss 18, 28 and zero directions.

At the proposed positions, all 1,440 quarter-degree targets at 350 mm are visible in the level folded screen, including a separate 3 mm inboard shift of each axis. Nominal 325 mm also clears but a 3 mm shift loses 12 there. At 300 mm **27 of 360 are missed** with minimum range enforced. These are geometric targets, including positions inside the swept footprint. No cliff, low-obstacle or personnel protection follows.

At radii 350, 400, 500, 1,000, 1,500 and 2,000 mm the separate [height and slope challenges](check/challenge.csv) miss zero of 360 with the empty tray or small cube in each arm state. The tall block loses **22 at 1 m** and masks the right stereo imager. No maximum payload height is qualified.

The D455 removes the rear-facing limitation in [L9](../l9/survey/README.md). From the glass at X205.6 Z715.5, the lower central ray of a 58° HD field tilted down by 10° reaches a flat floor about 884 mm ahead of the glass. Stereo also needs texture, calibration and minimum usable Z. Require independent low, rear, flank, overhead, person and cliff protection. SENS-05 through SENS-09 remain open.

## Geometry and method

World mm, +X forward, +Y body left, +Z up, azimuth positive toward +Y. Start with 2,098 [L9 records](../l9/model.py). Substitute [two rails](neck/register.csv). Apply [63 stationary records](design/change.csv) including 24 replacements. Drop IO14_S_camheadL and IO14_S_camheadR, replaced functionally by two D455 screws. Result 2,135 registered solids including gauges. Original [source](mount.py) and [ordered BREP](design/L10.zip). This is S30 with the folded G28 arm and fixed tray.

The [analysis](optic.py) checks actual registered faces after bounding-box culling. Exclude eight caster tool or sweep gauges and the transparent eye guard. A dot in [scanner.csv](check/scanner.csv) means no modeled face in range. Missing leads, clips, guard changes, real beam widths and optical effects remain open.

* **Arm and tray.** Group 87 S30 solids into three links. Rotate about −Y from shoulder (−12.6,930) in XZ with lengths 315 and 305 mm. Fold absolute angles −115°, +10°, −76°. Three static comparisons solve for a horizontal tip at (405,1067), (450,1067) and (450,1371.6) with 136/32 wrist offset, following G34. No intermediate motion or wall clearance claim. At Z458 on TR_pan floor compare empty, 40 cube centered at (267,−221) and block X230…336 Y−198…−120 Z458…750. [Payload checks](check/payload.csv) log pairs passing the strict bounding filter for load versus body and arm, and arm versus changes.
* **Laser.** 360 rays per scanner for seven imposed planes to 2 m. [Parallel directions](check/cones.csv) show fore loses 129…231° and aft loses 0…53° plus 307…359° at nominal height, empty. Their origins differ. [Target rays](check/blind.csv) use each scanner-to-target vector and actual length, including lengths over 2 m. [Challenge](check/challenge.csv) requires at least one sensor to see the target under nominal and all four combinations of ±2 mm, ±1.5°. Circles use the axle datum above. The targets are ideal vertical lines spanning both beam heights. The separate [early placement comparison](check/raised.csv) uses a body-centered circle at X0, earlier axes X219 and −214, Z648.8 and 637.8 with bounding upright plates, folded arm and empty tray. It loses 31, 16 and 3 samples at 500, 1,000 and 2,000 mm respectively. Do not mix these datums. The quarter-degree screen omits both scanner gauges in the optical band as a cross-check. The full one-degree study only omits the transmitting scanner.
* **Depth.** [Four apertures](check/depth.csv), 33 × 19 rays each, raw fields from [source notes](source/depth.md) at glass, then +3° total on both axes at glass and 4.55 mm inset. With cap in place all 627 rays hit its plate per grid. With cap and screws digitally removed all 627 clear for empty and cube, every arm state. The tall block covers 138 nominal and up to 147 expanded right imager samples. Physical opacity and image quality remain unproven.
* **Eye.** Four counterfactual headings 0°, 90°, 180°, 270° with gaze yaw and elevation each −10°, 0°, +10°. The [external screen](check/eye.csv) traces 17 × 9 rays from 80 to 2,000 mm against stationary geometry plus posed arm and load. Use the [inner stack](../l8/interfaces/README.md) separately. At 4 mm assumed inset all open rays pass. At 5 mm the rim clips 22 of 153 per pose. Facing forward with folded arm all exterior rays clear. Facing right with raised arm, +10° gaze and −10° elevation loses 49 of 153. These poses cannot be commanded under the [existing restraint](../l9/restraint/README.md).
* **Head independence.** The 697 rotating solids stay above Z869.5 inside a conservative 231.10 mm radius for yaw at neutral pitch. Each body sensor ray stays below this cylinder or crosses its bottom outside the radius while traveling outward. The analysis asserts this per sampled ray. No coupled pitch or cable proof is implied.

## Multi-floor survey interface

Preserve body-fixed time, sensor and frame IDs, clock uncertainty, per-beam timing, exposure intervals, synchronized body pose and measured head and eye angles. At 10 Hz the chassis moves 15 mm per scan at an assumed 0.15 m/s. Reject observations lacking motion compensation. Screen ≤5 ms clock error and repeated extrinsics within 2 mm and 0.2° as provisional fixture objectives. An index alone cannot measure head position.

A future authorized survey needs floor and room identifiers, reliable doorway and landing localization and reacquisition after elevator travel. Pause crossing if sill, door sweep, people, floor identity or shutter state is uncertain. Keep egress clear and allow normal door closure and latching. Never bypass access controls. Preserve operator stop, consent boundaries and export approval. Flag missed rooms and masked regions. No room capture or navigation software is included.
