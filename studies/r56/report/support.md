# G52 independent support review

**Keep the stationary study only.** The two unbraked catch wheels recover 5,184/5,184 single-contact static cases at the nominal drops. The same triangular contact model fails 40 travel and 48 stationary disturbances out of 10,368. Losing both right supports fails 1,296/1,296, even assuming intact shared rails.

## A lateral mass shift is insufficient

At the reach500 posture, use +24 mm X, ±24 mm Y toward the missing front wheel, 2% grade along X and a 22.2 N reaction at 1,219 mm. The sensitivity below rotates only that reaction. Set the rear caster heading to the adverse tangent from the front catch to the same-side caster trail circle. With +2 kg·m lateral redistribution at fixed mass, X and Z, the planar margins are

| Lost front | Axial | 30° toward lost side | Normal to edge |
|---|---:|---:|---:|
| Right | +8.94 mm | −2.52 mm | −8.25 mm |
| Left | +11.90 mm | +0.63 mm | −4.74 mm |

At 30° neither supports the tilted solution with the 1.5 mm nose gap. Even before tilt, the right loss requires a shift above 2.269 kg·m and the left below 2.068 kg·m. These are hypothetical directions, not a claim about every door. Bound the interaction vector and contact offsets or move independently supported catches outboard. Recheck corner load, turning, obstacle strikes and braking together.

## Resolve the load path

The 1 mm linear impact model gives 3.335 kN front, 1.440 kN rear. G52's common 96 mm root lever combines the longer rear reach and larger front load. Using actual axle-to-root offsets 65/96 mm, adverse fore-aft force 0.35 times vertical, 1.5 prying and one concentrated tension fastener gives front/rear combined proof fractions **1.102/0.894** at 1 mm, **0.937/0.764** at 2 mm. Stroke and energy absorption remain unverified.

The transverse end screws point along Y. Their axial forces cannot react a torque about Y. For a shear-only transfer of that torque use opposing X forces 28 mm apart at Z26/54 and axle-to-tie offsets 74/105 mm from X108/−124. With one end taking all of the front event at 1 mm, the worst screw sees 10.02 kN shear. The equivalent proof fraction reaches 0.986 including assumed 55% preload, before other frame loads. Require a defined antirotation interface, joint stiffness, slot and thread checks, verified stroke and independent foundations. Neither the proof screen nor the wheel catalog establishes an impact rating.

## Arrest remains open

At friction 0.60 only 2,572/3,456 individual side bounds cover paired braking. The peak wheel demand is 2.983 N·m. One survivor can meet scalar force in 1,844 cases but leaves 12.33–20.11 N·m yaw at full demand. Even ignoring yaw, a 2 N·m survivor derated to 70% loses 0.0143 m/s² against gravity on a 2% descent at 110 kg. Establish both-side arrest after a single fault and verify actual reactions.

Run `python3 support.py` from this directory with `../G52/studies/g52/results/weights.csv`. Geometry and proxy constants are explicit in the script. Small-angle rigid support and impact sensitivities only. No fabrication, powered use or safety approval.
