# Startup, isolation and stored energy

**A smaller simultaneous demand fits the numerical budget. No reviewed hardware yet guarantees that demand.** Keep the battery, motor, brake-release and arm interfaces disconnected. A Raspberry Pi command, an output timer, a BMS trip or a fuse cannot grant independent motion permission.

## Operating envelope for systems review

The pack has a shared **12 A planning ceiling**. Reserve 2 A for uncertainty by screening normal loads at **10 A**, at least 23 V on the shared bus and 22 V at a loaded base input. No timer, sensor or switching error has yet been qualified against that margin. These are design targets. All simulated cases retain release = 0.

| Stationary or mobile case | Upper bus W | Base input W | Pack A | Bus V | Base V | Interpretation |
|---|---:|---:|---:|---:|---:|---|
| Unrestricted simultaneous start | 183.52 | 170.45 | 16.17 | 22.29 | 21.49 | Reject |
| Supervision and main control only | 46 | 0 | 1.82 | 25.23 | — | Requires verified essential loads |
| Bound for a stationary controller start | 46 | 171 | 9.40 | 23.67 | 22.93 | Only if no torque or brake release is possible |
| Early head load | 79.21 | 171 | 10.96 | 23.35 | 22.60 | Exceeds normal target |
| Base demand has fallen | 46 | 85 | 5.40 | 24.49 | 24.14 | Prove demand independently before handover |
| Survey limit | 116 | 85 | 8.48 | 23.86 | 23.50 | Includes all necessary sensors |
| Returned high demand in survey | 116 | 171 | 12.74 | 22.99 | 22.22 | Unsafe overlap, require hardware exclusion |
| Arm and rolling base | 233.89 | 85 | 14.11 | 22.71 | 22.33 | Reject even before stability analysis |

These rows use 25.6 V open circuit, 205 mΩ total source resistance and a separate 100 mΩ base path. [All 72 cases](source.csv) include the less resistive 125 mΩ case and both full-charge points. Even with 85 mΩ at 29.4 V or 29.2 V the original overlap draws **12.63 A or 12.73 A**. Increasing battery current capability alone cannot fix the shared path.

The 46 W reservation is a proposed upper bound including all idle parasitics, supervision, independent stops, contactor coils and any essential logic. Allocate no more than 25 W to compute **at the bus**, leaving 21 W for everything else. If essential loads require more, reject the handover. Never shed required safety sensing to make a calculation pass. The 116 W and 85 W ceilings include conversion losses on their respective downstream sides. The initial 170.45 W example represents about twice the rolling estimate. None is a measured motor or arm curve.

The two operating envelopes are alternatives. Stationary startup has the head, survey and arm loads physically inhibited and brakes held. Survey requires verified sensing, a restrained arm and a proven lower base demand including acceleration, turns, stopping and any brake release. If the 171 W pulse actually occurs at wheel breakaway, **the proposed separation fails**. Deny motion. Mechanical must supply current versus time, speed and torque, regenerative energy, brake currents, drive input range and input capacitance before selecting a controller.

### Hard constraints on a future controller

1. A deliberately reset physical safety chain must hold torque off and passive restraint engaged on loss of power. Both channels and independent feedback must agree. No automatic restart after battery reconnection, supply return or host reboot.
2. Keep high-current loads behind separate normally open isolation and a qualified DC protection assembly with monitored precharge. Prove no welded bypass, no short or battery-fed back path and the expected initial voltage. Limit aggregate capacitor charging separately from running loads. Monitor both input and output. Check actual voltage difference and current decay, with maximum time as a fault condition only.
3. During a stationary controller start, a hardware exclusion must keep discretionary loads open. When a protected drive input can be bounded to 85 W, verify the high-demand path is inhibited before enabling survey loads. No overlap on a single welded contact, stale sensor or timing fault. An independent current trip, undervoltage veto and retained energy for a controlled stop remain necessary. Require physical restraint on complete power loss.
4. Keep the base disabled for an arm task, a charge lead or an authorized workstation tether. Losing power must retain the arm mechanically. Regeneration requires separately rated absorption and reverse-blocking with a full or disconnected pack. No credit for charging into the battery. Source-side interruption alone can increase drive-bus voltage.

## Why a fixed current switch cannot enforce these modes

At 23 V bus, an 85 W load behind 100 mΩ requires 3.76 A. At 29.4 V the same 3.76 A could deliver about 109 W. At 23 V, 171 W needs 7.69 A. A fixed threshold sized for the low bus cannot enforce either wattage cap across charge states. Specify independent voltage and current supervision with demonstrated response bounds, or a stricter verified current-only envelope whose reduced low-voltage capability is accepted by mechanical.

| Commercial screen | Documented behavior | Decision |
|---|---|---|
| [PULS PISA-M-404](https://products.pulspower.com/us/pisa-m-404.html) · [timing, p.7](https://products.pulspower.com/us/mwdownloads/download/link/id/3888/#page=7) | 19.2–30 V, four 4 A channels. First starts near 50 ms, then typically 100 ms apart. Factory outputs on | Possible nonhazardous load sequencing only. No verified aggregate 12 A limit. No paralleling, traction or safety credit. Full-charge transient margin unresolved |
| [E-T-A ESX10-115-DC24V-4A](https://www.e-t-a.com/fileadmin/user_upload/Ordnerstruktur/pdf-Data/Products/Elek_Ueberstromschutz/DC/2_en/D_ESX10_en.pdf) · [US price](https://shop.stevenengineering.com/p/ESX10-115-DC24V-4A/e-t-a-electronic-circuit-breaker-1-channel-4a-24vdc-toggle-blade) | 18–32 V, high-side switch with IN+, 100 mV typical drop at 4 A, typical active limit 1.8 times rating. $137.79 before carrier | About 7.2 A may pass before limiting. A 171 W request at high charge can escape a fast cutoff. No independent safety isolation |
| [Blue Sea 6010](https://www.bluesea.com/products/6010) | Two switched circuits, 32 V DC maximum, 25 A switching, 0.36 kg | No identified contact proof or transient margin. No selection as service interlock. Do not size conductors by its large carrying-current headline |

None is in the selected cost or mass. A production DC-rated system would need verified fault current, DC interrupt and clearing curves, protected lead lengths and insulation, upstream and downstream thermal limits, reverse flow behavior, fuse selectivity, failure response and single-fault proof. No hobby high-energy circuit, component wiring values or procurement list is released.

## Reproducible calculations

[power.py](power.py) solves the higher-voltage branch by iteration. For open-circuit E, combined resistance R, upper load P, base terminal load D and common voltage V, base current B = 2D / (V + √(V² − 0.4D)). Pack current I = P/V + B. Repeat V = E − IR to 10⁻¹⁰ V convergence, and check that EI equals P + D + RI² + 0.1B². The model omits switching, EMI, dynamic battery impedance, motor transients and protection response. A numerical pass is necessary only. The 25.6 V / 205 mΩ stationary bound dissipates **18.12 W in the combined source path and 5.56 W in the base path**. Duration, connector temperature and hottest cell still require measurement. At 24 V / 205 mΩ that case falls to 21.91 V common and 21.10 V base. Do not infer availability from the battery label or state of charge.

[Capacitor sensitivity](capacitors.csv) uses I = CΔV/Δt with downstream loads off, plus 46 W / 23 V essential overhead. A 22 mF input reaching 29.4 V in 20 ms demands 32.34 A ideally and stores 9.51 J. Even a perfect linear ramp needs 323.4 ms at a 2 A charging allowance. A timer cannot verify a completed ramp or identify an open load. The 2 A cap, ramp shapes and input capacitances are sensitivity assumptions. Initial control-rail inrush, bypass differential and repeated-start dissipation are unknown. No default evaluation-board settings or previous startup fixture are proposed.

## Endurance and compute changes

| Use | Assumed time share | Source W at 25.6 V / 125 mΩ | Hours at 540 Wh usable if continuous |
|---|---:|---:|---:|
| Rolling survey with sensing and storage | 50% | 209.25 | 2.58 |
| Stationary arm proxy | 20% | 245.37 | 2.20 |
| Tethered desk | 15% | 87.83 | 6.15 |
| Awake | 15% | 61.74 | 8.75 |
| Weighted mixed use | 100% | **176.14** | **3.07** |

The scenario uses upper inputs of 110.7833, 230, 82.466 and 57.1208 W respectively plus an estimated 3.8886 W supervision increment. The base draws 85 W only in the first row. Input figures are planning proxies. [Eight scenarios](energy.csv) apply 60%, 75% and 85% usable fractions to 720 Wh for reserve, temperature, aging and the unusable tail. Do not subtract the modeled path losses twice. The 2.45–3.47 h spread is arithmetic. At 75% usable, 3 h allows 180 W, just 3.86 W above this estimate. Adding 5 W continuous bus load reduces it to 2.98 h. A voltage floor or qualification failure can terminate operation earlier.

Reserve a separately protected, removable compute supply and cooling interface. [Jetson Thor](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-thor/) spans 40–130 W module power. Its [development kit input](https://docs.nvidia.com/jetson/agx-thor-devkit/user-guide/latest/hardware_layout.html) is 9–28 V up to 8 A at Micro-Fit. Both full packs exceed it. Gross sensitivity at 88% conversion efficiency, without credit for a removed Pi and without carrier or cooling load, yields 2.40 or 1.59 h. The 130 W case exceeds the source limit. No direct connection or drop-in upgrade. Keep the Pi for this study.
