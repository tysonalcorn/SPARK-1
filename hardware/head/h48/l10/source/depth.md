# L10 D455 mechanical interface

Digital screening only, checked 2026-12-25. Keep isolated and independently supported. No fabrication, motion, capture or energized test release.

## Case and datums

Use the assembled **82635DSD455**. [RealSense 337029-017, March 2026, Table 3-56](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=70) lists material code 999WCT, K83122-100 with BMI055 or -110/-111 with BMI085. Record the revision for calibration. Exclude D455f, D456 and bare D450 substitutions.

[Table 3-53](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=67) gives **124 × 29 × 26 mm** (width × height × depth), each ±0.5 mm. Screen at 124.5 × 29.5 × 26.5 plus location and deflection allowances. Flatness limit 0.2 mm. Weight 116 g ±10%, upper 127.6 g before bracket, screws and cable. Verify installed mass and cap configuration.

[Fig. 10-12, camera drawing](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=142) gives the pattern. [Fig. 3-6](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=38) identifies the internal D450 apertures. Dimensions below use callouts without scaling. Units are mm.

Use X = 0 at front glass, +X forward toward the scene, +Z up, Z = 0 at nominal midheight. Y = 0 passes through the bottom tripod axis. **+Y is robot left and viewer right when looking at the glass.** Transform every point and ray into the installed frame. Centered housing and midheight rows are assumptions where ordinate tolerances are missing.

| Feature | Local position | Evidence and confidence |
|---|---|---|
| Rear fasteners | X −26, Y ±47.5, Z 0, enter along +X | High confidence in two M4 on 95 horizontal centers. Symmetry inferred. Hole position tolerance open. |
| Bottom tripod | X −15.8, Y 0, Z −14.5 | 1/4-20, max insertion 9. Depth is reference only. |
| Underside USB-C | X −19.86, Y −37.01, Z −14.5, exits along −Z | Reference only, 15.8 + 4.06 behind front, 6.14 forward of rear. Confirm recess and anchor positions. |
| Right stereo | Y −47.5 | Left imager minus 95 |
| Color | Y −11.5 | Left imager minus 59 |
| IR projector | Y +10.0 | Left imager minus 37.5 |
| Left stereo and depth reference | Y +47.5 ±0.1, Z 0 | [Table 4-21](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=92) controls the lateral distance from the tripod. |

Depth zero plane X −4.55 per [Table 4-17](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=89) and Fig. 10-12. Projected centers do not establish entrance pupils, aperture diameters or color extrinsics. The ±0.1 optical offset tolerance does not apply to mounting holes.

## Rear bracket and tool clearance

Fig. 10-12 limits **each rear M4 to 4.00 insertion** and recommends **0.4 N·m** at both points. Use the D455-specific drawing over the generic M3 language in [thermal guidance, p. 69](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=69). Use a flat 6000-series aluminum seat. Check contact, distortion and top cover access.

Two [Accu SSCF-M4-10-A2-BL](https://accu-components.com/us/metric-cap-head-screws/152208-SSCF-M4-10-A2-BL) full-thread candidates, M4 × 0.70, 10 underhead, Ø7 × 4 head, 3 AF hex, 2 socket depth. Confirm coarse pitch in the camera. Reserve an axial path behind each head for the actual bit and the withdrawing 14 long screw.

* **7.00 hard aluminum grip** gives nominal projection 10 − 7 = 3.00 including the tip. Proposed incoming limits of 9.80–10.20 length and 6.85–7.15 compressed grip yield 2.65–3.35 projection, leaving 0.65 minimum to the ceiling. These are inspection targets. Supplier tolerances, pocket depth, seating, finish and mounting-hole position remain open. Recalculate for recesses, shims or washers.
* At minimum projection a provisional one pitch lost at each end leaves 2.65 − 1.40 = 1.25 full-form overlap, about 1.8 pitches. This sensitivity flags a retention risk. Gauge actual thread starts, depth and tips. Require evidence for seating without bottoming, stripping, clamp loss, vibration, drop restraint and independent capture before release.

## Cable access

[Section 3.7.5](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=61) recommends a certified locking Type-C cable. [Newnex U3S1A01C12-020](https://newnex.com/documents/drawings/U3S1A01C12-020.PDF) is a stationary-route comparison, USB 3.1 Gen 1 A to C, 2000 ±30 long. Type-C plug width 20 maximum, molded length 31.5, two M2 on 15 centers. The 6.5 flange dimension excludes a central bulge. Verify anchor spacing, insertion, torque, overmold, certification and bend radius. Hold the [1 m alternative](https://newnex.com/documents/drawings/U3S1A01C12-010.PDF) because its title block identifies the 2 m version.

Initial plug-only withdrawal allowance 26 wide × 14 deep × 50 downward centered under the socket. It extends 0.86 behind the rear plane. Relieve any flange there. Separately sweep fingers, lock access, strain relief and bends. Keep the camera and USB host on the same side of continuous yaw. No twisting lead or USB through generic rotary contacts.

For future supported inspection isolate power, independently retain the camera, support the cable, release its clamp and both locks, then withdraw the plug straight down by its body before disturbing either M4. Verify reverse access and strain relief independent of the socket.

## Optical and thermal gates

[Table 3-49](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=65) gives HD depth 87° × 58° at 2 m. Screen both [raw stereo pupils](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=41) at 90° × 64°, RGB at 90° × 65° and IR projection at 90° × 63°. Expand full angles by 3° initially, then account for finite apertures and alignment. Preserve the factory laser assembly. [Table 4-12](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=84) gives minimum Z 520 at 1280 × 720 and 350 at 848 × 480. Retain independent near-field protection.

[Table 7-9](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=105) gives 3.46147 W input and 3.10147 W thermal design power at dual 720p30. Check inrush, voltage drop and host margin separately. [Table 3-55](https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf#page=68) gives powered ambient 0–35 °C and rear case 0–50 °C. Requalify in the enclosure. Future controlled checks must verify hardware privacy isolation, surveyed alignment, edge visibility, timestamped pose, disconnect and recovery. No recording without consent.
