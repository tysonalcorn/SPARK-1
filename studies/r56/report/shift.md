# R56 · Can installed equipment recover the lateral support margin?

**Give no safety credit for redistribution.** G52 needs a 20.26 mm shift toward the left at the 98.710 kg parked test mass to gain +2.0 kg·m. The actual Y limits are −346.7 and +283 mm. Keep the sculpted skin, structure, tray and USB reach, actuator positions, 500 g object, removable packs and safety reserves fixed. No ballast, unallocated floor mass or future purchases count.

## How much can move?

| Retained assembly | Ledger mass | Trial ΔY | Gain | Independent parked solid check |
|---|---:|---:|---:|---|
| Pi stack, 23 entries | 0.1363 kg | 70 mm | 0.00954 kg·m | Four M2.5 screws each intersect 9.817 mm³ of the tray |
| HC with plate and terminals, 8 entries | 0.8307 kg | 25 mm | 0.02077 kg·m | Nominally clear here, output hits the left web at 30 mm |
| B5 with plate, 6 entries | 0.3722 kg | 50 mm | 0.01861 kg·m | Nominally clear here, plate hits the web at 60 mm |

Even granting the Pi a replacement support, these trials yield **0.04892 kg·m**, or 0.496 mm of CG movement. The residual would require 4.878 kg moving 400 mm. HC and B5 are conditional geometry comparisons only. Establish electrical role, positive mounting, harness access, cooling and consequences of losing a module before counting any shift. The test compares individual final positions against the parked host, excluding proposed cabinet geometry. No service path, tolerance or physical validation follows.

## Deliberately generous ceiling

Hold X, Z and orientation fixed. Translate each listed rigid group separately until its outermost point reaches +283 mm, even allowing overlap and ignoring the actual narrower torso. The 247 inherited electrical details are split by function. EE51 D26 and Uarm replace D_AM and D_DC24 with only 10 and 13.5 mm left, respectively. EE52 adds two 12-piece carriers and a hypothetical controller cabinet. Even including safety and sightline groups as a mathematical relaxation gives **1.776 kg·m**. Freezing E25 and IO14 lowers that to **1.342**. Keeping the drive rack and yaw cabinet on station lowers it to **0.755**. These are bounds on those groupings only. No redesigned load path is assumed.

G52 still has three front-right tilted misses at +1.0 kg·m. Its first sampled zero-miss offset is +1.5. Revisit the supporting contact location and independent attachment under loss before revising the electronics. Repeat both front losses, tilted reactions and braking with actual loaded moments.

## Provenance and replay

From the report directory run `python3 shift.py R54_ROOT R55_ROOT --cad` using the same checkout roots as `service.py`. Omit `--cad` for standard-library ledger checks. R54 supplies the S49F ledger, updated retention identities, EE51 changes and retained native solids. R55 supplies S50 poses, L29 increment and EE52 future, modules and rack trial. The revised two stubs alone differ from S49F by 0.546 kg. Use the 36 actual G52 retirements once. Nine addition lots cover 22 parts, two bars are modified in place. Net change −1.67589 kg. No S51 or EE53 assumptions. Research only.
