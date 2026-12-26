# R50 · L25 alternative

**Retain the panel-only study for review. Reject powered yaw and physical release.** The alternate actuator lacks a designed torque reaction seat, and the capture hoop lacks a qualified independent foundation.

[ZeroErr eRob manual V3.49](https://dl.zeroerr.cn/static/en/eRob%20Rotary%20Actuator%20User%20Manual_V3.49.pdf), tables 2-3/4, 3-1, 7-1, 18-2/3/4 and §§2.2.1, 3.1, 7.1. The examined manual has SHA-256 `a17206e08509d12f4a3ae604d2eafb54061268adab78d54c57073c1e8d7bf591`. Confirm the ordered V5 suffix against the eRob80 family tables. Two corrections matter.

- At 80:1 the 29 N·m rating applies at 2,000 input rpm, **25 output rpm**. The 37.5 rpm figure is maximum speed. The 56 N·m start/stop limit does not establish the permissible shock or brake torque.
- The 48 V ±10% range and factory 44–55 V bus window overlap at **44–52.8 V**. L25's proposed 43.2 V lower bound can trigger undervoltage. Require margin for startup, line drop and regeneration within the common window.

The 75 N·m static friction value applies stopped, disabled and unpowered. Occasional dynamic impact requires both speed and load strictly below 10% of applicable maxima. At 3 rpm the 150 ms delay alone spans 2.70° without deceleration. At 5 rpm even the speed screen fails. Using 56 N·m as a sensitivity gives less than 5.6 N·m versus the 19.77 N·m challenge. Dynamic capture remains unsupported.

Independent calculation gives 69.012 N·m at the bearing versus 124 permissible, 2,686.88 N equivalent static load and 6.067 factor versus 3. Constant load L10 of 12,951 h at 3 rpm is conditional. All 27 strip cases reproduce. At 242 N, 1.2 mm drop and 0.10 mm crush, 6.292 kN peak becomes 7.112 kN local. A 10 mm contact strip gives 2.743 GPa nominal bending stress beyond a credible elastic model. The shared yoke and six anchors cannot contain their own failure.

The occurrence audit reproduces 2,047 panel-only and 2,024 alternative IDs. Head masses are 6.162586 and 4.762181 kg. The latter reaches 6.041181 kg with 350 g mount reserve and 929 g other provisions, plus 200 g remote. Keep alternatives separate.

The 14 × 14.6 mm plug diagonal is 20.23 mm. Independent section integration reproduces 284.762 mm³ interference through the Ø18 bore. The Ø13 bundle also exceeds the Ø9.9 stem. L25 records clear ±Y bends and blocked ±X exits. R42 centerline gives only 35.5 mm inside radius for Ø13. Require a qualified post-feed termination, lead bend and strain control, protected channel assignments, and slip-ring insertion before the two power rails. No whole-route or throughput credit.

Run `python -B neck.py` with the adjacent extracted L25 study. Cable bend counts are tabulated evidence, separate from the analytic plug check.
