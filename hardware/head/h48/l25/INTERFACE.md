# L25 integration

## S47 import

Apply [the occurrence delta](S47-delta.csv) in order. Always use the complete source S46-full.zip. For the panel study apply only panel rows. For the potential integrated yaw study apply both groups. Check the resulting ID sets against reference.zip and alternative.zip. Do not add the 24 temporary pickup bodies or any cable or tool gauge to the vehicle mass. Keep the same top datum Z984.70, skirt radius 47.9 under the crown, yoke footprint and Z865 base, 1219.2 mast tip and four independently removable panels. The upper hat bottom is Z971.4. Reserve a removable precision seat at the lower opening, R42 bend toward +Y or −Y and a vertical service corridor for the separated feed before E25_SR1/SR2. Retain the panel-only input as the primary fit reference. The alternative is a conditional packaging comparison.

## What systems can compare

Use the exact S46 2,035-body input shared with G46. Retain post1 at Z440.5 in the receiver. The new cage posts are post_h0 through post_h3. [Lineage](lineage.csv) preserves all 702 original S46 head and collar entries with retirements. [Panel](panel-mass.csv) and [cartridge](capture-mass.csv) contain additions. Six shared bolts count once. Do not add the table fixture to the vehicle. Each of the two shown assemblies has the same coverage and head shape as L24. The vehicle model remains a service and fit study, with no base chosen.

| Case | kg | Z mm |
|---|---:|---:|
| S46 as adjusted with 0.5 kg payload | 103.355 | 339.81 |
| S46 panel change | 103.380 | 339.95 |
| S46 cartridge and 350 g seat sensitivity | 102.329 | 334.06 |
| EE47 A contactor comparison, corrected original hub | 102.613 | 350.01 |
| EE47 A with proposed cartridge and seat reserve | 101.587 | 344.32 |
| EE47 narrow D, 80 mm shoulder, original hub included | 103.618 | 352.59 |
| D 80 with cartridge and reserve | 102.592 | 346.98 |
| D 90 with cartridge and reserve | 103.303 | 350.99 |

These are independent moment deltas to each frozen baseline. See [totals](totals.csv) and [D mass](D-mass.csv). EE47 A uses its own body companion and a contactor allowance. Add back 128.153 g to its conditional hub deduction before replacing the original drive. D uses the conservative row and the complete G46 reference. Its 90 shoulder remains a mass calculation. Do not superimpose A's 30 Ah islands on D's narrow energy layout. The net high reduction with mount provision is 1.026 kg. Neither model resolves an inherited 300 mm combined CG target. Head mass includes the catalog allowance at the gauge centroid for reproducibility. The actual actuator mass offset, seat, thermal plate, independent catch, connector and coiled service leads need an installed weighing and CG audit.

## Continuous rotation connection

The stationary housing and sleeve sit below the bearing. The power and network channels must stay physically separate from any yaw motor winding or drive return. The upper bundle rotates with the output and passes through its hollow center. The only flex above it is the bounded tilt and eye loops. No uninterrupted through cable between a stationary and moving endpoint. The [section witnesses](witnesses.step) are alternative clearances, never installed items. The [bend gauges](bend.step) are twelve separate paths. XYZ is the global S46 frame. X is forward.

* The [rotarX QS1 06004S](https://www.rotarx.com/en/produkt/ethernet-slip-ring-rx-eth001-qs1-06004s/) is a comparison for one Gigabit circuit and 6 × 4 A plus 4 × 2 A. Verify exact suffix, flange, 0.13 N·m friction, noise, voltage, thermal derating and both endpoint drawings. The nominal Ø22 body, 43.6 length, Ø9.9 × 8.2 stem and [flange reserve](https://www.rotarx.com/wp-content/uploads/RX-ETH001.jpg) were screened. There is space at the target but the insertion cylinder below crosses E25_SR1 and SR2. Assembly must precede these rails or move to isolated module assembly. No stator bracket or rotating spline is designed.
* The previous near 7.1 A concurrent motion challenge cannot use one 4 A channel. Each dedicated protected positive and return must meet continuous and inrush limits separately. Never parallel contacts for capacity. Preserve independent overcurrent and travel limits, branch isolation, emergency shutdown and no automatic re-enable. Verify simultaneous peak, hot stalled mechanisms, cold start, short, dirty contact, undervoltage, regenerated energy and controlled power loss. Do not derive a complete power assignment from conductor count.
* [Belden BE43886](https://www.belden.com/products/cable/ethernet-cable/industrial-ethernet-cable/be43886) and [Alpha 5855](https://www.alphawire.com/products/wire/hook-up-wire/premium/5855.aspx?device=pdf) set separate bend and cable-size sensitivities. Their sizes do not specify the rotary supplier's leads. [Phoenix 1656725](https://www.phoenixcontact.com/en-us/products/data-plug-vs-08-rj45-5-qip20-1656725) at 14 × 14.6 has a 20.23 diagonal. The connector gauge intersects the Ø18 through hole. The [factory termination option](https://www.rotarx.com/en/individualisation/cable-assembly/) would require a verified, unterminated feed, correct IDC range and a qualified post-feed termination. A Ø13 witness cannot fit the Ø9.9 stem itself. Head-side fanout, torsion relief and matched lead spec remain open.
* Ø13 straight up hits both regulator boards and the shelf. R42 centerline bends start at Z982, exit at Z1024 and continue 20 along ±Y. The Ø6, 10.5 and 13 clear that segment. Both X exits foul electronics. These are alternative gauges, with no endpoint or vendor outer-fiber bend compliance credit. A 42 mm minimum inside radius would require adding cable radius. Verify available wall, strain relief, termination, tuning, isolation and the entire endpoint route. No tested throughput.
* For future authorized evaluation, test 1000BASE-T while turning repeatedly both ways, with synchronized measured yaw, pitch, eye and exposure time and explicit invalidation on stale messages. Initial acceptance targets are no unexpected resets, no CRC increment, no winding up, no uncommanded motion and bounded fault response during open-circuit and power interruption. Match live stream aggregate and latency to actual acquisition requirements. Validate glare, shutter opacity, banding, common-mode noise, high current, audio azimuth and clock drift before relying on survey observations. Keep independent stationary navigation sensors active only under an approved test plan. Require consent, operator stop, authorized areas and export approval. No recording was made.

## EE47 energy

[Leg replay](legs.csv) reproduces all 46 EE47 A reference legs at each open-circuit point before substitution. For the new integrated actuator the old yaw and brake release are both removed. Scenarios use total incremental 48 V watts while disabled or moving, respectively. Lower is 0 and 0, s1 is 3 and 25, s2 is 6 and 50, s3 is 10 and 95. The current sensitivity uses 10 and 196.8 from 48 × 4.1 solely as an electrical scale. None is a measured standby, peak limit or guaranteed brake consumption. The retained control allowance is 2 W. Efficiencies are 90% warm and 82% stress in the comparison. Add 3 W per island. Require a regulated 43.2–52.8 V output with proper shutdown and energy return protection. Neither the 42 V low point nor full-charge 54.6 V can be directly connected. The weak upper battery point during s2 stress reaches 40.39 V before wiring loss. Demand at the simultaneous fault and ambient temperature limits remains unqualified.

The compact D study uses the protected four-module series proposal only for modeling. [Narrow traces](D-legs.csv) match the previous D upper reference, preserve independent drive Ah, and substitute L25 sensitivities. The table gives maximum **individual leg** consumption for s2, 42 V and 0.15 Ω upper, 51.2 V and 0.44 Ω drive. Dispatch allowances 12 and 5.4 Ah respectively. A degraded drive allows 4.2 Ah.

| Route | Warm upper / drive Ah | Stress upper / drive Ah |
|---|---:|---:|
| 3 h mixed | 9.54 / 4.13 | 13.44 / 7.05 |
| 4 h mixed | 12.66 / 5.52 | 17.86 / 9.44 |
| 469.38 min survey, one leg | 30.72 / 11.22 | 42.55 / 19.07 |
| Three survey legs | 12.70 / 4.47 | 17.70 / 7.50 |
| Six survey legs | 8.35 / 2.80 | 11.74 / 4.63 |
| Six legs with delay | 9.13 / 3.05 | 12.95 / 5.06 |

A regular six-leg stress profile is only 0.26 Ah below the upper limit. The delayed profile misses. Power interruption must occur at a preapproved stationary holding point with supported load, ports protected and state preserved. A modeled cold, supervised exchange is not autonomous continuity. With five 30 min exchanges and return overhead, six legs already occupy 769 min before recharge delays. Do not assign A's recycle times to D. Include waiting, charger restrictions, export, scan validation, closure and return to a safe floor before planning a mission. No unattended swap, dock or hot transfer is selected.
