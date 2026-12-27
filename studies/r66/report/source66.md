# R66 | Direct hub decision

**Keep both hub substitutions out of the build.** The least expensive wheel misses the uphill torque requirement. Moving a dual-ended shaft inward also increases the force needed at the sole surviving right brake.

## Price and rating checks

USD per unit and four bare units, checked 27 December 2026 UTC. Sample arithmetic excludes shipping, controls, reaction mounts and independent arrest. US availability and delivered prices remain open.

* [UUMotor SVH6D](https://www.uumotor.com/6-inch-brushless-dc-robots-hub-motor-with-encoder.html) lists $145 ($580), 150 mm, 2.5 kg, 3.5 N·m rated and 7 peak. The 80 kg maximum lacks a clear combined load basis. In G63 `results/landing.csv`, filter positive rise and `RFfree=0`. Of 96 intact-drive phases, 40 lack a grip solution. Even the lowest factored demands among feasible phases are 7.478 N·m at 6.35 mm and 11.135 at 12.7 mm. This compares unchanged 150 mm chassis loads, before redesign or mass credit.
* [ZLTECH ZLLG65ASM500 V1.0](https://www.robotmotor.com/zltech-6-5inch-48v-500w-200kg-load-pu-tire-hub-servo-motor-with-encoder-for-agv-robot-product/) and [seller sample](https://zltech-hubmotor.en.made-in-china.com/product/bQLUPqJHsehg/China-Zltech-6-5inch-24V-48V-500W-200kg-Load-Single-Shaft-Double-BLDC-Gearless-Electric-Drive-Wheel-Hub-Servo-Motor-for-Handling-Robot.html) give $200 ($800), 165 mm, 200 kg per pair. The 48 V table specifies **7 A phase current**. At 10 N·m and 260 rpm the shaft produces 272 W. Do not budget 500 W sustained shaft output or 7 A pack draw. Resolve 4.85 kg in the table versus 5.4 kg in the description and the advertised friction coefficient 0.5 versus G63 floor assumption 0.60. No independent stop rating found.
* [ZLLG65ASM250-L-B sample](https://zltech-hubmotor.en.made-in-china.com/product/zFvmOVYcnQWk/China-Zltech-6-5-24V-150W-6-5nm-200rpm-4A-BLDC-Waterproof-120kg-Load-Robot-Wheel-Hub-Motor-Engine-with-Emb-Brake-Encoder-for-Automatic-Conveyor.html) lists $300 ($1,200), 24 V, 6.5/10 N·m drive and 5 N·m electromagnetic brake. The [250-L manufacturer table](https://www.robotmotor.com/zltech-6-5inch-24v-48v-150w-120kg-bldc-electric-hub-servo-motor-for-distributed-robot-product/) covers a different suffix with 170 mm diameter and 5.5/16 N·m. Neither supplies a guaranteed hot, power-off emergency stop torque, delay and energy for the quoted braked unit.

## Missing stop boundary

G63 `results/mass.csv`, folded vault travel, +24/−24 mm offset, 137.308 kg. Right front supports weight but loses braking. For straight longitudinal braking on a 2% downgrade at 0.05 g, use slope-normal weight W = 1,346.26 N, u = 0.02 + 0.05√(1 + 0.02²), half-track b in mm. From yaw balance the right rear needs factored traction 1.5 W u (1 + 59.724/b)/2. Pitch caps **both rear wheels combined** at W (176 − 31.866 − 344.864 u)/374 = 431.92 N normal.

At b = 245.5, 87.89 N traction requires 439.43 N normal at μ = 0.20. Even giving the entire rear load to that wheel falls short. At the inward UU and ZL gauges (201 and 180 mm) this rises to 458.46 and 470.72 N with the same CG. Mass cancels from the inequality. Both inward gauges also have tread conflicts in `results/alternative.csv`. Require an independent braking path retaining front traction or a new demonstrated contact and load distribution. A stronger rear brake alone cannot meet this design factor. Digital screening only.

G63 archive SHA-256 `f31ddb240b357b4e84af7181fad25b80cd274c3cc004644c303fc3a7789a23a8`.
