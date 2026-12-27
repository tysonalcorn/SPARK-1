# L37 • A cleaner collar still needs an independent radial restraint

**Retain the exterior changes for design review. Hold rotation and physical work.** The upper panels now have a filled lateral recess on each side and the four stationary shoulder panels flare up to the collar. The independent moving eye and camera remain distinct from the closed side details. The 56-LED appearance, long arm, tray and wheel pods should be preserved. No new motor, brake or backup attachment is evidenced by these changes.

## What changed in the solids

I imported the B36 and L37 assemblies, each with 2,474 solids. All occurrence names matched and only six volumes changed by more than 0.01 mm³. A Ø2 mm centerline cylinder on either side at X−33 and Z1006 crosses zero old panel material and 7.225–7.226 mm³ in the new panels. The metered thickness is about 2.30 mm. This demonstrates a real change to the surface. It gives no impact, seal or optical rating. For the render, the two cheek meshes add material to the existing panels. The four collar meshes replace complete parts. Color bands are finishes.

At the model's 1.27 g/cm³ density the changes add 10.89 g to rotation and 140.57 g to the stationary skin. Charge only the delta once. This is solid stock, excluding slicer fill and support waste. At one inherited gaze position, azimuth −10°, elevation 0°, half the bearing mass rotating, the first moment falls from 2.905 to 2.573 kg·mm. The retained 250 g at 170 mm, 1 mm axis allowance and 1.1152 kg·mm mast challenge still produce about 3.10 N·m at 4.5 g per horizontal axis. This is a single-pose sensitivity. No stop response or balance at all poses follows from that number.

## Where motion fails

I rotated the moving rail and cap +96° about world Z, then applied signed offsets in millimeters. With Y−2 at nominal height, the low-profile cap clears the front shoulder by 1.754 mm while the rail intersects keeper 0 by **17.067 mm³** and keeper 2 by **9.252 mm³**. The upper cushion at station 0 remains 0.70 mm clear. At pure Z+0.75 the same pad intersects the rail by 4.061 mm³. These are rigid failure witnesses. They do not establish that the indicated displacement occurs or predict force through a pad. In the separate cap screen, Y−3 and Z+1.5 leaves 0.731 mm. Y−4 and Z+1.5 overlaps by 1.806 mm³.

**Decisive gate.** Axial pads cannot be credited for this lateral impact. Require a separate rated radial reaction or prove the metal contact as an intentional stop under combined translation, tilt, drive loss and one unavailable keeper. Include runout, tolerances, rebound and changing keeper geometry with yaw. Demonstrate retention when the spindle or its head attachment separates, including the common roof and deck. Require a downstream brake with verified minimum torque versus time, independently limited residual drive and measured stopping angle below the smaller of the guard allowance and 10° with uncertainty. No increased travel can be credited from the cap change alone.

## Service implication

All eight straight 120 mm tools clear at radius 1.75 mm. Larger 3.4 and 8 mm gauges fail all eight. Verify tip, holder, recess and hand reach before selecting tools. All 16 initial mesh trials stop at their starting contacts. The separate guided study samples 420 carried-part positions and flags 15 rows on the left. Rigid CAD gives zero positive common volume at the two sampled left interfaces at rest and 1 mm out. With that 1 mm withdrawal and just 0.1 mm transverse bias into the interface, the front left panel overlaps the guard bond by 45.41 mm³ and the rear left overlaps seal 2 by 11.54 mm³. Front and rear adverse X directions are opposite. Establish which adhesive or gasket travels with each panel, keyed release directions, actual compression and wear. A contact flag alone cannot diagnose binding. Neither a removable collar alone nor a rigid clearance pass establishes serviceability.

## Replay

From the report directory run `python3 -B head61.py ../L37 | cmp - head61.txt`. Five pinned tables are required. The B36 reference pose is recorded directly from Bgaze36.csv with the source digest in the script. With CadQuery 2.7, add the original geometry directory as a second argument to check the two original BREP assemblies and collision witnesses. The public replay reports captured CAD results without regenerating them. This review authorizes no procurement, fabrication, lifting, charging, powered trial or operation.
