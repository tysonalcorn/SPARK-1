# L9 • Parked head review

**Keep the robot closed, restrained, independently supported and isolated.** This is a digital service study. No fabrication, assembly, service, lift, powered test, motion, capture or procurement is authorized. The S30 design remains the repository baseline.

[Three-page illustrated review](SPARK-1-L9-Review.pdf) · [Review sequence](access.md) · [Native changes](cad/N9.zip) · [Component register](bom/README.md) · [Restraint](restraint/README.md) · [Power](power/README.md) · [Survey](survey/README.md) · [Reproduction](replay.md)

| Head in the registered pose | Neck cutaway with one cover shown apart |
|---|---|
| ![Ivory dome with a central dark pupil, amber surround, three bars and an antenna](figures/park.png) | ![Neck section with one cover displaced forward to reveal the deck fasteners](figures/door.png) |

These are renderings of registered solids. In the cutaway, removable navy sections are highlighted teal and deck fasteners orange. One cover is displaced 151 mm for clarity. The iris is a color assignment. Both renders omit the transparent eye guard. The input model's camera disc is **open** so the lens can be seen. A physical parked article would require opaque closure, absent power and data connections, hard microphone mute and verified isolation. The circular side opening in R5_panel_2 remains exposed. Require guarding and ventilation review at that port and every other opening.

## What changed

Four sliding doors in the existing neck profile expose four pairs of fasteners. The M8 tips move 1.6 mm above the support underside. That clears the posts over the modeled tolerance ranges. **The joint still lacks a strength rating.** The stationary plates, shoulder, tray, dome, 56-position iris, central camera, gaze, pitch, mast and both body sensor stations remain in place. See the [unchanged upper module and scale study](../l8/SPARK-1-L8-Assembly.pdf) for the underlying geometry. The new limits here take precedence.

| Question | Digital result | Remaining decision |
|---|---|---|
| Can a driver reach the deck? | [220 checks](results/access.csv) matched 200 intended clear paths and 20 deliberate obstructions. All eight axial gauges are blocked with covers in place and clear when open. | Loaded holder, captive return, harness routing, torque reaction and hand clearance need proof. |
| Can the joint retain the head? | [Four pairs](cad/threads.csv) clear the posts. Broad tolerance leaves just 4.68 mm effective M8 thread. [One M8 lost](restraint/README.md) reaches 346 N direct uplift in the exceptional case. | Measure actual thread, preload and material. Resolve bearing abutments and qualify independent catch and failure loads. |
| Does yaw clear at +1°? | **No.** The native Boolean returned zero, but a radius 0.10 mm sphere at (75, 115, 936) lies inside both stays. Direct overlap at +0.01° exceeds 4 mm³. | Preserve all stays and locks. A continuous Ethernet channel does not release continuous yaw, pitch, eye or mast movement. |
| Does the cheek lock at minimum lift? | **No.** A 3.75 mm rise leaves 0.12 mm interference even after fully consuming fixed guide clearance. [Keeper review](keeper/README.md) narrows the study to 4.19–4.31 mm at 14.8–15.2°. | Keep badge closed. Centering, actual screw threads and loaded retention remain unverified. Eye and rotary repairs stay workshop-only. |
| Can current limiting alone protect the rotary link? | **No.** At 18 V, lost branch limits demand 5.710 A. At 29.4 V, 3.197 A can evade current detection. [Independent current, power and branch cutoffs](power/README.md) and a [forward slew constraint](power/limiter.md) are proposed. | Feed bridge absent. No second path through signals or shields. Require qualified rotary and transient data, torque-loss containment and actual layout. |
| Does the sensor layout cover travel? | [Sampled apertures](survey/README.md) show a forward laser blind sector, rear-facing depth gauge and eye rim sensitivity. | Require additional protection, measured pose timing, privacy controls and consented coverage verification for multi-floor surveys. |

## Exact integration

Use world mm with +X forward, +Z up. Apply the [L8 replacement](../l8/README.md) to S30 first. Keep 1,257 S30 records outside L3 and add the 801 C7B occurrences. In [register.csv](cad/register.csv), remove the **12** nonempty `replaces` IDs once and insert all **52** ordered labels and corresponding BREP solids from N9. The result is **2,098 occurrences**. Retain the world origin. [model.py](model.py) performs this substitution. Prior F3 pilot locations and shear-transfer problems are unchanged. Do not stack N9 over existing guards or replace the S30 head module alone.

- [399 candidate pairs](results/joints.csv) involving a changed solid show no Boolean overlap above 0.00001 mm³ in the registered pose. This screens the changed interfaces. The stay false zero demonstrates why a Boolean pass alone cannot certify clearance.
- Head increase **91.534 g**. Estimate **5,060.557 g** including the unchanged 489 g planning reserve. A separate frame adjustment of **5.593 g** includes four steel washer gauges. The 2,431.659 g pitch estimate includes 169 g of the original reserve and leaves **18.341 g** to a provisional 2,450 g ceiling. No new moving mass was assigned. Verify all actual parts, harness, finishes and balance. The 5.2 kg load assumption allows just 139 g above the dressed estimate.
- [L8 optical, audio and rotary allocations](../l8/interfaces/README.md) still apply subject to [updated audio and sensor checks](bom/audio.md). The depth module, head lens and four body microphones have separate privacy and calibration requirements.

**Integration decision** — retain the parked S30 baseline and use the [S30 detail register](bom/S30.csv) for its cost review. Preserve L9 as a separate unpowered alternative pending independent review of fastening, bearing, restraint, service and electrical gates. No home disassembly or movement is inferred.
