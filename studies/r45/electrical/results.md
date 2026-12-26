# EE41 independent power and R100 review

**Hold.** From the review root run `python3 -B electrical/check.py`. This uses only the frozen EE41 ZIP and Python's standard library. It recalculates battery-side energy from the supplied mission event seconds and electrical loads. It separately reconstructs the four-wheel grid from stated parameters. All results are conditional models.

* A 75% usable fraction and 20% reserve on that fraction permit 60% nominal dispatch. The positive N50/N60 combined margins vanish at high duty. These phase loads retain the legacy mobility proxy. Neither the time budget nor the event-average current demonstrates R100 endurance, inrush or thermal performance.
* At 42 V open circuit, 0.35 ohm and 41 V upstream of the one-volt drive allowance, the allowed total is below assumed service alone. Even at 0.15 ohm, 118.5 kg and 70% gearing, only one of the 64 R100 scenario envelopes passes both voltage and contact screens. These are parameter combinations, not odds. Group maxima are independent. The 35.01 Nm, 15.25 A stress belongs to a contact-ineligible group. The 33 Nm catalog reference at 3000 motor rpm does not qualify sustained crawl.
* At a sharp 6.35 mm drop, the edge moment arm divided by the residual radius exceeds 0.35. Even maximum modeled front friction leaves a downhill contribution. This explains why a stronger brake alone cannot restore yaw balance. The descent uses 80 mm lateral offset, a 22.2 N contact and idealized side modulation. The added 118.5 kg cases also fail every single front or rear loss. No transient, wheel separation, fault containment or actual braking qualification follows.
* Resolve the installed voltage and thermal window with time-aligned auxiliary and traction demand, then recheck the actual wheel/edge geometry and independent stopping paths before choosing battery capacity or drive. No powered or physical release.

```text
EE41 3e407c2a73d9e660bb6a7550ecae8698f26fd1b0e7f50395e1c0fa231f312c1c
N40 combined minutes, Wh, dispatch margin Wh, drive min V, max A 469.379 1398.011 -246.011 38.027 8.495
N40 high minutes, Wh, dispatch margin Wh, drive min V, max A 469.379 2441.261 -1289.261 36.814 11.961
N50 combined minutes, Wh, dispatch margin Wh, drive min V, max A 469.379 1401.214 38.786 37.988 8.605
N50 high minutes, Wh, dispatch margin Wh, drive min V, max A 469.379 2456.206 -1016.206 36.747 12.151
N60 combined minutes, Wh, dispatch margin Wh, drive min V, max A 469.379 1404.54 323.46 37.948 8.72
N60 high minutes, Wh, dispatch margin Wh, drive min V, max A 469.379 2471.745 -743.745 36.676 12.354
At 42 V and 41 V bus floor, allowed total W (.35/.15 ohm) 117.143 273.333 service only 199.924
0.00635 distributed of 16 contact, voltage(.15), both 16 1 1 stress Nm A CuW tractionW busW Rmax 23.08737 10.05719 59.99662 124.73583 328.07841 0.12497
0.00635 one edge of 16 contact, voltage(.15), both 2 0 0 stress Nm A CuW tractionW busW Rmax 29.10896 12.68028 86.15933 153.80551 357.87483 0.11457
0.0127 distributed of 16 contact, voltage(.15), both 15 0 0 stress Nm A CuW tractionW busW Rmax 29.26478 12.74816 93.83144 173.61047 378.17491 0.10842
0.0127 one edge of 16 contact, voltage(.15), both 0 0 0 stress Nm A CuW tractionW busW Rmax 35.01159 15.25155 125.04411 208.29121 413.72267 0.0991
Front maximum braking force per normal N -0.021612 critical mu 0.374445
none mass kg (76.9, 99.16, 110) supported/balanced/total 26 15 48
none mass kg (118.5,) supported/balanced/total 10 6 16
one front mass kg (76.9, 99.16, 110) supported/balanced/total 52 0 96
one front mass kg (118.5,) supported/balanced/total 20 0 32
one rear mass kg (76.9, 99.16, 110) supported/balanced/total 52 0 96
one rear mass kg (118.5,) supported/balanced/total 20 0 32
```
