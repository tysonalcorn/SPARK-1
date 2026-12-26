# R59 • Four-corner drive evidence

**Keep the 629.7 mm envelope and leave selection open.** One set of four drives serves mechanical E-WH and electrical WH-S, with AX separate only for unbundled cords. Independent monitored restraint remains unresolved.

The [b-drives family sheet, PDF p. 7](https://b-drives.com/wp-content/uploads/eWheel_family_2025.pdf#page=7) supports S at 48 V, 400 W, GA-05 reduction 7360/247, 140 × 44 mm, 34 N·m nominal, 103 peak and 90 mechanical braking. The 500 kg gearbox load label supplies neither mass nor combined impact and side-load limits. Preserve the bottom vent while protecting the IP00 motor. The 503 W L variant adds 89 mm to L2 [on p. 9](https://b-drives.com/wp-content/uploads/eWheel_family_2025.pdf#page=9). Matching wheel and ratio alone cannot identify the short unit. Neither this brochure nor the [configurator](https://b-drives.com/ewheel-fts/) establishes a 5 kg equipped S option in this review.

EE56 with the finned supply and L32 assumes 5 kg per complete station. At a 110 kg comparison with 2 kg growth G55 at 110.139 kg needs ≤4.465 kg per corner on average and S53 at 110.432 needs ≤4.392 kg. Keep this distinct from the 2.129 kg growth sensitivity. Verify exact order drawing, mass with brake, encoder, tread and leads, mounting reactions and winding.

## Two-sided torque check

At 0.06 m/s the motor turns about 244 rpm. At 7.6 Arms and 0.167 N·m/Arms reaching 34 N·m needs 89.9% gear efficiency. Assuming 65% gives 24.58 N·m. The controller needs a lower bound to deliver torque as well as an upper bound for heating.

Run `python3 vendor59.py TABLES` on the EE56 tables directory. All 884 retained S53 level allocations passed their mechanical screen. Their peakA column is the maximum of four phase RMS demands. At efficiency η use D = peakA × 0.65 / η. For total error ±e Arms the command must fit [D + e, 7.6 − e] to guarantee both limits under the frozen allocation.

| Assumed η | Maximum D | Maximum e at that case | Rows without an interval at illustrative e |
|---|---:|---:|---:|
| 65% | 5.310 | 1.145 | 662/884 |
| 50% | 6.903 | 0.348 | 833/884 |

Illustrative e = 9.3% × 40 A / √2 assumes a 40 A amplitude full scale and sinusoidal conversion. The [Technosoft XZ manual §3.16.7](https://technosoftmotion.com/wp-content/uploads/P091.022.iPOS8015.XZ_.UM_.0825.pdf#page=39) gives measurement accuracy, not total tracking error. Counts flag missing evidence and cannot predict actual failures. Resolve full scale, hot torque constant, phase inductance, switching ripple, calibration drift, independent limits and zero-speed duty. Do not borrow peak torque or treat phase current as DC demand.

## Restraint

The [family emergency example](https://b-drives.com/wp-content/uploads/eWheel_family_2025.pdf#page=14) lacks the exact corner's timing, energy and duty. At 70 mm radius 90 N·m implies 1,286 N tangential against only 162 N grip per corner at equal support, 110 kg and μ = 0.60. Unloading can reduce this to zero. EE56 models 1.154 A per cold coil. [XZ §3.16.10](https://technosoftmotion.com/wp-content/uploads/P091.022.iPOS8015.XZ_.UM_.0825.pdf#page=40) gives 1.5 A continuous PNP on OUT0, but [§3.5.5](https://technosoftmotion.com/wp-content/uploads/P091.022.iPOS8015.XZ_.UM_.0825.pdf#page=20) permits firmware control. Neither pickup nor independent restraint is proven. Require coil timing and suppression, load-side capture after gearbox failure and a separately approved contained corner test under representative reactions before restrained full-base checks of split grip, unloading, power loss and residual yaw. Digital research only. No physical test or release.
