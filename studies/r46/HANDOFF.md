# SPARK-1 • R46 independent decisions

**No complete configuration qualifies for fabrication, handling, charging, power or motion.** Keep S30 parked. The MP-400 is a credible commercial lead for a controlled, straight, level test hall only. The 48-inch crown can be retained in an initial geometric overlay. The current packages cannot yet deliver an autonomous multi-floor survey together.

## What can fit together

The [independent overlay](overlay.py) combines 232 retained S42 articles with the nine G42 adapter bodies and 730 non-bench L20 records. The 240 shared S42 records are counted once. Both separate face cover sets are included only as a provisional closed-body study. The lower ring and original posts are retired, the middle group rises 45 mm, and the upper ring stays at Z865. The head reaches Z1219.2 mm in this comparison. No positive volume appeared across the tested structure-to-adapter and neck-to-structure pairs.

**A clear overlay still lacks a receiver.** The six proposed rail access axes at X±140, Y0 or ±78 contain solid material through all 13 mm of the adapter. The L20 collar has 18 touching pairs, but the drive foot is 9 mm from its nearest structure and the guard 29 mm away after removing bench components. Provide actual receiver geometry, fasteners, independent load paths and service clearances. The manufacturer's 100 kg standard rating is for the top plate at Z381. The design rests at the profiles at Z411. No beam, clamp or tipping rating can be inferred from the plate limit.

| 110 kg gross comparison | N40 | N50 | N60 |
|---|---:|---:|---:|
| Separate payload pack, kg | 11.10 | 13.80 | 16.60 |
| Partial gross with head, adapter, posts and covers, kg | 96.70 | 99.40 | 102.20 |
| Remaining after also including three bare arm actuators, kg | 10.95 | 8.25 | 5.45 |

The N60 remainder starts at 14.53 kg with G42's placeholder head. Replacing 5.5 kg with 8.505 kg leaves 11.52 kg. Adding 0.805 kg of new posts and 2.918 kg of structure and covers leaves 7.80 kg. The three historical joint candidates consume another 2.35 kg. The outstanding receiver, guards, links, gripper, tray, retention, electronics, survey hardware, skin, harnesses and service supports still need a full reconciliation. The 110 kg figure is a design comparison, not a manufacturer gross limit. Raising it to 125 kg leaves more mass but loses all 96 high-drag tractive screens. [Base sources and failure bounds](base.md) · [Mass ledger](mass.csv)

## Most useful next design decision

1. **Explore a narrower, taller, independently protected supply bay behind removable front panels.** The N60 box in the existing orientation exceeds post spacing by 17 mm. At three center heights it hits 68, 28 and 20 modeled parts. A purely geometric alternative of 247 × 148 × 313 mm at Z480, enlarged by 5 mm per face, clears the 241-body frame at rest. A 500 mm forward draw touches the two upper front skins. Omitting just those two skins leaves 5 mm to the nearest retained part. Other upright test boxes show similar space. No orientation of an actual battery is authorized by this result. Require a supported, restrained enclosure, leads, installation path, documented battery orientation and mass, and a new CG and service review. No slot has been reserved for the rest of the robot in this calculation. [Volume study](space.txt)
2. **Retain an N50 comparison for lower duty only.** A centered 298 × 206 × 145 mm case at Z480 with 3 mm per face clears the forward sweep by 1.63 mm. At 5 mm it hits two panels. Translating the start 4 mm forward yields 3.49 mm clearance but projects 6.32 mm beyond the current side-skin X limit. Check that volume against the visible front, tray and wiring before preserving the exterior. [Sweep](bay.csv) · [Offset results](witness.txt)
3. **Close both power budgets before selecting a vehicle.** Neither N50 nor N60 clears both energy and 40 V in any of the 32 inherited high-use overlap cases. At peak concurrence and 350 mΩ the N60 has 17.82 Wh above reserve but drops to 38.25 V. A separate target of 150 mΩ, 0.2 V series loss and 1 W auxiliary load plus 10 W uncertainty gives 40.69 V. Full moving-scan uplift and full door overlap then give N60 +93.81 Wh and N50 −194.19 Wh. Even removing that extra door overlap leaves N50 −10.55 Wh. These are conditional electrical targets. The independent base would also need to average at most 92.04 W on its own 720 Wh dispatch assumption over the 469.38-minute route. No measured base endurance supports that budget. A supervised cold exchange is a separate service scenario. [Reproduction](power/notes.md) · [Coupled cases](joint_duty.csv)

## Other holds

* **Motion.** A 300 ms fault at +2.4 m/s² from 60 mm/s needs 4.11 m/s² braking to stay inside 0.20 m. The high 110 kg model's longitudinal reserve permits 1.53 m/s² and lateral reserve 0.97 m/s². Dynamic braking, independent no-restart, steering loss, door forces and sill crossing remain open. Optional scanner and transducer coordinates also indicate a possible 652 mm span against the 630 mm target. Confirm the exact sensor configuration.
* **Head.** The IKO component's 4.199 static factor clears the high-accuracy comparison of 3. The motor peak of 12.4 N·m does not cover the 24.27 N·m adverse yaw. Both straight rotary paths collide. A 0.01 mm clocking displacement interferes at the otherwise clear pilot. All eight late dock drivers are obstructed. The $1,762 dock comparison belongs to a separate stationary fixture and is incomplete. [Head evidence](neck/README.md)
* **First article.** Hold both S42 samples. Each loose rail loses caul overlap at 20 mm, reaches the bench edge at its center at 25 mm and meets the bar only at 29 mm. A positive independently restrained nest, end stops, overhead retention and catch must precede handling review. The 32 nominal checks do not clear the 36 of 144 lip conflicts. [Tabletop evidence](tabletop/decision.md)

## Identity

[Published R45](https://github.com/tysonalcorn/SPARK-1/tree/eb71c6e28cead6dc743a9f61861e82b07802c733) matched all 326 GitHub file object IDs. The independently reconstructed tree is `530ce1a7ae57d82892543114cc39e1853bc69f11`. Main remained `111f0800b9665d278829ec153df25a1536158e7b`. This is per-path Git identity evidence, not a second full content download. All four [R46 input ZIPs](sources.csv) matched the requested digests and 308 member records. No publication, physical testing or purchasing occurred.
