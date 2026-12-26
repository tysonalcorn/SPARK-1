# EE49 · Electrical boundary and qualification

Functional allocation only. All branches isolated and physically held. No approved circuit to energize.

```
U13S OEM charge receptacle ─ guarded interlocked service bay ─ U charger
U13S protected discharge ─ SB50 ─ FU ─ lockable isolation ─ monitored U contact pair
      ├── U supervision under separate branch protection
      └── latch + guarded startup path + discharge proof ─ U test points
             ├── AM arm regulator, independent high cutoff, reverse block + absorber
             ├── yaw regulator + local absorber, separate brake release interrupt
             ├── HC 24 V + local limits to independent rotary pairs and sensors
             └── B5 + independent OVP to main Pi and user-authorized services

D13S OEM charge receptacle ─ guarded interlocked service bay ─ D charger
D13S protected discharge ─ SB50 ─ FD ─ lockable isolation ─ monitored D contact pair
      ├── protected independent D24 stop supply + brake energy supervision
      └── latch + guarded startup path + discharge proof ─ D test points
             └── reverse-current barrier, local energy sink, four protected controller feeds
                      └── four independent encoder, phase and thermal harnesses
```

Take supervised supplies after their source fuse and service break, before main contacts. These paths require their own surge protection and positive off verification. Main contacts A and B in series may not both be bypassed by a precharge path. A stuck precharge path must be isolated upstream. Provide two-pole service separation, guarded residual live source ends, mechanical charger-versus-run exclusion and independently monitored contacts. No traction return in the shell or battery-to-battery bridging via logic, shields, diagnostic USB, Ethernet or a charger. Use segregated shield terminations and rated isolation at cross-domain interfaces. Protective bonding, leakage and DC insulation under faults are open.

## Source and startup

The B30 sheet pp. 2–3 identifies the 54.6 V 5 A charger, country AC lead and discharge extension in the kit. Use the 50 A JBD option for comparison only. Both demand-limited continuous and peak operation still require the controller and system limits of the actual option. Four nominal 700 W motors total 2,800 W vs 2,000 W for 13S or 2,500 W for 14S. Independent power limiting does not establish a manufacturer's exception to an application-size limit. Obtain applicable evidence before selection. With no such evidence, both are **blocked**. Software current settings and BMS trips receive no protective credit.

* [Precharge](tables/precharge.csv) brackets 10 and 50 mF loads. At 54.6 V and 33 ohm ±5%, initial maximum 1.742 A and 95.1 W. 50 mF takes up to 7.98 s to reach 99% unloaded and stores 74.53 J. A five-second short can dissipate 475.46 J in the resistor. A 34.65 ohm path allows only 15.76 mA standing load at 99%. Even a normal controller can prevent completion. An assumed 2.2 kilohm bleeder may require 263 s to 5 V. No fixed delay is acceptable evidence of discharge.
* RSD-300C-24 and -48 cite 45 A typical at 48 V startup, already above the provisional 22.5 A feed limit. Require fully inhibited staged loads, external independent current limitation, voltage difference, monitored current and time-window checks with latched abort. Observe at load and source sides separately. Verify open, shorted or continuously connected ballast, missing load, bleed failure, welded contacts, BMS opening, loss of either supervisor and no automatic retry after thermal recovery. Pack capacitance limits, actual standby load and sense circuitry are unresolved. No protected cold start established.
* Compare LP-CC-30 DC fuse plus USCC1 covered holder at each discharge source. The fuse's 20 kA interrupt at 300 VDC does not establish assembly SCCR, BMS contribution, time-current selectivity or protection upstream of that fuse. Confirm manufacturer lead protection, actual short current, DC time constant, conductor temperature and fuse let-through at all points. A 30 A time-delay fuse does not cap at 22.5 A. Two GX11TAC contacts per island are a size reference. Contact duration and inductive fault break require actual curves. NC auxiliaries alone do not prove force-guided feedback or open poles. Coil pickup up to 1 A for 75 ms each, about 1.4 W hold each. Do not install an extra external flyback diode on a suppressed coil. Auxiliary coil controls, hardware monitors, reset authority, independent overcurrent cutoff, branch breakers, cable protection and installation space are unselected.
* 10 AWG stranded copper as an electrical budget only, insulated source/return, separate route for encoder and power. At about 3.28 milliohm/m at 20 °C a 2 m return-inclusive path uses 6.56 milliohm before contact and hot-copper effects. The 35 milliohm scenario covers all external path loss, **not** a wire specification. Validate terminations, OEM gauges, actual lengths, breaking, bend, grouping derating, abrasion, creepage, shielding and temperature. The 833.57 W case after 15.6 Ah deposits 12.94 W in that modeled path, up to 25.25 W in the 60 milliohm cold case. Winding and case temperatures are unmeasured.

## Branch ratings and loss mechanisms

| Case | Evidence | Disposition |
|---|---|---|
| D bus with four iGVD71 | 11–80 V motor input, 9–36 V logic, two 18–36 V STO channels. 71 Arms depends on thermal plate below 75 °C. | Only pursue direct protected D if MTA approves the full loaded and regenerative range and a guaranteed supply limit. STO alone cannot restrain wheels. |
| D regulator trial | SD-1000L-48, 19–72 V input, nominal 48 V 21 A. At 15.6 Ah, 833.57 W reference uses 19.23 A at 43.35 V direct. Motor-only 90% conversion alongside 160 W separate allocation uses 20.98 A at 43.29 V with 74.84 W added. Add 9 W idle sensitivity for mission traces. | 23.5 A catalog full-power input at 48 V already exceeds project screen. 1,011.50 W adverse direct needs 23.41 A or 25.65 A regulated even before idle allowance. Fan, heat, reverse isolation and placement fail review. |
| Upper 48 V yaw | 80H constrained to 44–52.8 V. B30 reaches 54.6 V. The highly loaded 15.6 Ah service sensitivity yields 43.25 V at the weak end, 5.91 A new-branch input for the 196.8 W scale plus brake. | No raw feed. RSD-300C-48 at 48 V 6.3 A gives 2.2 A nameplate headroom over 4.1 A only. Its 55.2–64.8 V OVP lies above the terminal maximum. Require independent fail-high interruption, local energy sink, UV action and proof under actual peak. No placement approved. |
| Upper AM, HC and B5 | Retain separate U-fed arm, 24 V and main logic supplies. Prior hot AM demand 8.942 A vs 9 A after 15.6 Ah leaves 0.058 A. The separate yaw study relieves AM, does not reduce total source duty. | Upper battery does not share D even though AM sits on the D-side tower. Verify protected crossover path before accepting packaging. B5 startup and fail-high path remain held. |
| Rotary interface | Body-side yaw and stationary audio. Dedicated Ethernet-rated rotary circuit and three distinct 4 A pairs under study, no paralleled contacts. A 0.2362 ohm lead pair alone drops 0.945 V and dissipates 3.78 W at 4 A. | 4.872–5.710 A historical combined loss-of-limit cases cannot cross one 4 A pair. Separate local hardware cutoffs, full current DC rating and thermal evidence required. No live head. |

Retain the lateral head routes only as L26 comparison. Enlarged plug sweep clears to 40 mm, interferes at 60 mm. Do not thread an assumed terminated plug through the 18 mm motor bore. Use a qualified factory lead or skin-first access after actual drawings. Keep bounded eye flex separate. Stationary microphone hard mute, camera shutter and active indicator stay independent of host commands. Physical consent gates for video, input and export remain open.

## Stop, regeneration and heat

For a 6.35 mm lip, centered park and 0.055 drag coefficient, [threshold](tables/threshold.csv) gives 19.28 N·m under shared elastic support vs 29.96 N·m concentrated, compared with 23.6 N·m at rated speed. The latter implies 27.33 Arms via a peak ratio proxy vs 19 Arms nominal. At 0.24 ohm per phase, 537.81 W summed winding heat, about 1,076 J in a two-second exposure. At +24 mm offset and 0.07 drag, 33.78 N·m and 684.06 W. Require independently confirmed current convention, actual torque curve, stall duration, insulation, cooling, PTC response, surface temperature, mechanical load sharing and wheel traction. Never extrapolate peak duration or guaranteed torque from nameplate power.

[Stop](tables/stop.csv) is a kinematic lower bound. At 0.06 m/s, 0.05 g and 150 ms delay, 12.67 mm runout and 6.74 J for one 6.35 mm descent plus translation. Excludes rotary inertia, sustained drive fault, slope and carried loads. One-side loss creates yaw. A 12 ms contact release is not a wheel stopping time. Require independent balanced mechanical arrest, maintained direction control and loss-of-power restraint. Static actuator brakes cannot stop a moving load. Retain arm catch, head support, stow inhibition, bumper/cliff stop, door force limits and tether lock independently of the host and motor commands. No real door, elevator, host or descent trial.

The BC72-50 is a **non-safety dissipation comparison**. Nominal 56 V trigger with 4.7 ohm internal element gives 667 W, exceeding its 250 W five-second rating. Only 3.79 J ideal headroom from 56 to 62.4 V at 10 mF. The 60 V plus 2.2 ohm parallel case already draws 40.04 A nominal against 40 A maximum. Continuous duty in [dump](tables/dump.csv) ignores tolerance and thermal lag. Overtemperature disables the device for three seconds. Obtain independent reverse-current blocking and trip paths that retain a qualified sink after source or BMS opening and never rely on pack charge acceptance. Neither this device nor a software brake satisfies the blackout case.

## Evidence required next

Require controlled documents for actual serial options, no-reverse permission, pack stiffness and charge behavior, keyed mating parts, terminals, fault curves, trip/recovery latencies, regulator overshoot and DC stop interruption. Only after separate approval, use isolated low-energy emulators with captive loads, independent cooling and dummy fault injection before any pack. Prove independent stop on brownout, release wire short, contact weld, broken feedback, gear or wheel disconnect, loss of charger interlock, stale command and jam. Confirm slow and abrupt thermal shutdown, no automatic motion restoration, safe wait and manual reset. No procedure here authorizes energized testing.

### G48 cross-check

G48's own 6.35 mm concentrated case uses rated-point 23.6 N·m / 19 Arms and a different loss and auxiliary model. It gives 24.12 Arms and 645.13 W. The independent EE49 peak-ratio challenge gives 27.33 Arms and 833.57 W for the same heavy torque. Applying the same 42 V open, 0.15 ohm simple source gives 39.34 V in G48 and 38.78 V in EE49. Both fail 40 V. This Thevenin comparison is a separate challenge and is never stacked on a loaded supplier graph. Mechanical G48 also reports a parked center 31.29 mm outside the remaining support triangle after front-right support loss. Confirmed wheel retention and independent braking precede power release.
