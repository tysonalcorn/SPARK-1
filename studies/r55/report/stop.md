# R55 independent check of L29 yaw and secondary restraint

**Keep yaw mechanically parked and separately supported.** The sector increases angular clearance. The candidate lacks a demonstrated power-off stop and qualified independent retention. This is an offline model only. No handling, fabrication, power or motion approval.

## Manufacturer evidence

I checked the [ARTUS AHM specification, pages 11–12](https://artuscn.com/wp-content/uploads/2026/10/ARTUS-AHM-Mid-Size-Harmonic-Actuator-Specification.pdf#page=11) for AHM-080-069-R51 with brake. Source SHA-256 `284afcbd1dde88bf6134eb801aaca82114b20468d591e3f006e1f63cb8b1dfd3`. Page 11 lists 1.11 kg, 24–48 VDC, 340 W, 32 Nm at the industrial rating point, 42 Nm maximum average robot load, 69 Nm start/stop peak and 77 rpm output peak. It gives 1 Nm for the brake and 746.7 g cm² inertia in the braked variant. No reference-side conversion, allowable speed for externally driven rotation, emergency energy, release or engagement timing, or guaranteed fail-state was established. Do not credit the drive torque as brake torque or multiply the 1 Nm by 51. The separate 10.42 kN radial, 23.68 kN axial and 320 Nm bending limits give ratios 37.06, 97.46 and 4.65 against the 4.503 kg challenge. Combined rating, interface stiffness and low-speed thermal limits remain open.

## Additional speed and travel limits

[Calculations](stop.py) and [results](stop.txt) reproduce all 480 L29 stopping rows by work balance and all 504 bounded delay rows. The model assumes constant assisting torque T through the stop and instantaneous full brake torque B after delay. Total travel for B > T is (initial kinetic energy + B × free angle) / (B − T). Of 480, 200 cannot arrest and 39 more meet or exceed the provisional 33° window. **Two further angle passes exceed 77 rpm by engagement.** Treat the catalog peak as a screening reference until the supplier specifies permissible overspeed under backdrive. No remaining case constitutes qualification.

At the 0.028509 kg m² sensitivity, 1 rpm initial speed and 4.24 Nm assistance, the 9 Nm assumption gives 29.68° after 60 ms delay, yet reaches 86.21 rpm at engagement. The speed reference is crossed at 53.51 ms, or 52.11 ms starting at 3 rpm. At 6.3 Nm the tighter angular limits are 49.62 and 48.23 ms respectively. Real torque buildup, supervision, sensor and drive latency, backlash and uncertainty must fit within measured bounds. The low inertia is a centroid sensitivity. Gear-reflected inertia, friction and actual disturbance histories can change these numbers materially.

All 27 tab screens agree. The 35° case measures the nearby stop from the command edge. If restraint fails and assistance persists **from −25° toward +60°**, 85° free travel at constant 4.24 Nm adds 6.29 J. The same 0.20 mm triangular contact assumption at 72 mm radius gives 63.0 kN on one tab, up from 26.0 kN across 35°. This deliberately adverse comparison ignores starting kinetic energy and losses. It does not predict actual impact force. The end limits cannot be credited for arrest.

## Opposed hook contact

All 45 off-axis rows reproduce. With 242.98 N axial and 68.86 Nm bending, the required line of action is 283 mm off axis. In the ideal 95.5 mm reaction-radius model the minimum opposing force is (68.86 / 0.0955 − 242.98) / 2 = **239 N**, even before considering discrete hook positions. The missing-hook peak includes simultaneous signed reactions near +886, +121 and −765 N. Opposed upper and lower faces must therefore engage, across their clearances, before crediting this static equilibrium. It is not a model of first contact. At the nominal 0.70 mm gap and 1.25 mm assumed stroke the peak proxy is 2.77 kN. At 1.30 and 0.50 mm it becomes 6.38 kN. An absent pad removes the assumed compliance.

Require independently rated support beyond the common roof, baseplate and posts. Verify the engagement sequence, rebound, differential clearances, one missing hook or pad, common support loss, and loss of drive or communications on a separately approved, contained inert fixture. Require measured worst-case output brake response and speed, retained lead clearance, and an independent overtravel channel before reconsidering any motion.

Run `python3 -B stop.py` from report with the unaltered L29 loads, off-axis, braking29, delay and tab-load CSVs under `../L29/`.
