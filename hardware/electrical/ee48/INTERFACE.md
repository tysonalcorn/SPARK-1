# Service architecture and witness plan

**All hardware states held.** These are requirements for subsequent independent review. There is no validated build, lift, connection, charging, operation or autonomous docking procedure.

## Electrical separation

```
D52 OEM BMS · discharge XT90F target     U48 OEM BMS · SB50 target
      | cap / keyed fixture                   | cap / different fixture
      + F-D + manual service break            + F-U + manual service break
      |                                       |
      + independent monitored D24             + independent monitored U supervision
      |                                       |
      +- KDa -- precharge/verify -- KDb        +- KUa -- precharge/verify -- KUb
      |                                       |
     TP-D, discharge proof, dump             TP-U, discharge proof
      |                                       + AM 48 + reverse blocker + sink → arm
      + 4 protected motor branches            + HC 24 + local OVP → ring and sensors
      |    11–80 V drives, plate cooling      + B5 + local independent OVP → main
      + separate brake interruption           + optional 48 V regulated yaw and sink
          and verified holding                   L25 comparison only
```

Each source has a dedicated insulated return, source-adjacent fault containment, shrouded break, fuse, thermistor and independent UV/OV, current and manual trip paths. No common charging link or cross-return via CAN, Ethernet shields, diagnostic USB, speaker or structure. Use isolating interfaces with controlled bonding and inspect all chassis leakage and shield currents. The charge branches are OEM-only, mechanically incompatible keyed service fixtures required *before* a charger enters the work area. Both products may expose XT60. Red/blue labels, software and a common reversible adapter are insufficient to stop 58.8 V reaching a 54.6 V pack. Hold charging pending certified captive exclusion, polarity and actual charger drawing. The source-side terminals, BMS leads and charge outlet can remain live with all switches open.

Each contactor pair is a functional allocation. Provide verified independent means of breaking power under either fault, monitored trip and manual reset. Precharge may bypass only its intended contact with another positive isolation element still effective. No uncontrolled auxiliary startup connection. A failed resistor, welded bypass, open bleed, incorrect charger, high contact resistance, early insertion, simultaneous restart, open feedback, missing temperature input, interrupted host, loss of either source or open cover latches inhibit both motion channels. Demand independent motion arrest, direct support and brake-seat confirmation before arm/head power can fall. Preserve passive restraint after source loss. Two-channel STO, independent brake cut and monitored stop require separate validation even with no Pi and both controllers misbehaving. A spring brake without a dynamic rating cannot be credited for arrest. No brake release on battery insertion. Verify loss of one brake, one pack, threshold traction, yaw, slip, slope and tip with an independently contained test rig before mobility review.

## Connector and harness schedule for dimensional review

| Station | Proposed path | Physical inspection gate |
|---|---|---|
| D01 | OEM 14S harness, XT90H-F target and documented mate M. D+, D− by actual keyed polarity. 10 AWG copper interface study. | Factory variant, exit coordinates, covered ends, maximum OD, paired routing and crimp or solder qualification. Require a latched shroud and secondary fixing. No motion allowed with loose pigtail. |
| D02 | Separate insulated XT60 charge tail from factory, capped and captured, Z241. | No access until physical chassis isolation. Do not infer polarity from connector body. |
| U01 / U02 | U-only SB50 discharge, manufacturer contacts and color key pending. Upper-only charger. | Pin and lead drawing needed. Maintain separate 13S harness continuity records. |
| TP-D / TP-U | Insulated differential proof points downstream of all contactors and again at each trapped capacitor. | Independent live-dead-live proof and held-open latches through service. Verify no supply or stored voltage at vehicle terminals. Source ends always guarded. |
| D24 | RSD-300C-24 with its own surge limiter, trip and energy budget. Four separate controller branches, monitored brake supply and secondary release cutoff. | Verify brake current vs decay and feedback and transient clamps. Phase current can greatly exceed pack amperage. Per-phase terminals and exact OEM harness still unresolved. |
| U-AM/HC/B5 | Retained separated 48/24/5 V supplies. Upstream 48 V motion limit, local fail-high disconnects and retained arm. | End-to-end OV waveform under pass-through fault, safe privacy power loss, Ethernet cable disconnection and cold boot inrush remain test gates. |
| U-Y | L25 eRob80H candidate, dedicated 48 V rail if needed. | Preserve both lateral R42 routes to L26. Keep actuator supply and drive return below rotary output. Only approved head-power and protocol-rated Ethernet conductors traverse moving interface. Ø20.23 connector diagonal does not pass Ø18 bore. Factory unterminated route, strain relief, isolation, moving duty/heat still required. |

No pin numbers, earth strategy or manufacturing wire lengths assigned without OEM drawings. The D cavity reserves Ø18 paired sleeves. First curved centerline 3 + π×27/2 + 4 = 49.4 mm to the plug. Vehicle lead 5 + π×24/2 + 35 = 77.7 mm to the break above the deck. These are geometry gauges. The stub ends at Z339. The real bend, additional slack for removal, downstream route around the arm converter, chafe guard, terminal strain relief and splash enclosure are still absent. Require manufacturer permission for fixed and moving bends and equipment-grade preterminated leads. If the bend minimum exceeds available space, reject this exit. No splicing or shortening OEM leads. A 2 m round trip 10 AWG 3.28 mΩ/m at room temperature with 22% uplift drops 0.18 V at 22.5 A, dissipating ~4.05 W excluding connectors. Two degraded 5 mΩ contacts add 5.06 W locally. Cable length does not establish ampacity. Verify hot bundles, abrasion, mating wear and pressure on the outer sleeve.

## Protection screens

* 22.5 A is a provisional 75% design loading of 30 A, not the trip point. LP-CC-30 + USCC1 is a comparison. Independently qualified fast current limiting, branch fault selectivity, trip latching and a non-load-break service interlock are required. Validate maximum available DC short at every point, BMS disconnect and reverse path, pack fault before external fuse, actual holder SCCR, conductor let-through, DC time constant and inductive breaking capability of each pole. Prospective short is unknown. No claim of 20 kA system protection.
* A raw RSD-300C-24 start at listed typical 45 A can exceed the provisional feeder. Inhibit power until actual input capacitance, turn-on thresholds and reset, pickup current and independent inrush limiting are known. Idealized 10 mF at 58.8 V stores 17.29 J. At a hypothetical 2 A initial precharge, 29.4 Ω sees 117.6 W and requires about 1.35 s to reach 99% with no load. This is an energy scale only. The full stack and simultaneous pickup have no such guarantee. Terminal proof must include a failed-open precharge or bleed, no automatic retries. The fault study in limits.csv only brackets example capacitance and resistance.
* Separately block reverse current to the batteries and DC converters. Provide independently triggered sink, OV cutoff and discharge monitoring on each regenerative link, safe without pack or firmware. A 10 mF capacitor at 58.8 V tolerates just 2.18 J before 62.4 V. A 107.47 kg vehicle descending 6.35 mm releases about 6.69 J before rotor inertia. Continuous slope, yaw/arm lowering and full-charge or BMS-open events require sink ratings and trip coordination. The drive's 80 V catalog maximum gives no protection to a 62.4 V input. No wheel voltage range beyond the stated nominal value is assumed.
* Test later only with separate approval. First qualify exact parts and fuse curves, an inert cradle and independent restraints, then controlled low-energy fixtures with isolated electronic loads, differential instrumentation, thermal logging and passive guards. Verify independent stop paths and single faults, before high-current or any dynamic tests. No intentional pack short, bypass or unattended charger.

## Cold service sequence for design review

1. Plan a level secured service region clear of doors, elevator thresholds and evacuation traffic. Permit only an authorized operator or trained technician. Require assisted capture of the vehicle and upper body, stowed/load-free arm and retained head. Abort if independent restraint cannot be proved.
2. For future software, save only a consented local checkpoint with floor plus room ID, incomplete scans, revisits and export state. Loss of a checkpoint or authorization requires a new scope review. Never auto-resume controls. No software implemented.
3. Verify physical isolation, guarded terminals, latch, bleed and absence of hazardous voltage on every vehicle side. No live connector interruption. Keep support dogs engaged. A cabinet safety barrier must remain between operator and pack conductors. Any unresolved source path prevents access.
4. Inert model order only. Remove six D skin screws with temporary face support. Clear the two skins with protected guide. The exit relief needs a separate closed guard before use. Support and remove the face bar and its two screws. Extract and securely park the de-energized vehicle branch along the guarded lane. Keep OEM ends capped and supported. The altered draw lugs require a crosshead starting 5 mm farther out than G47. Mate both M6 pullers before releasing either travel lock. Prove runner elevation, yaw, both foundation paths, anti-runback, full thread engagement and independent tool-safe lock against backdrive. No reliance on the leadscrew alone.
5. Retain independently anchored receiver and catch structure throughout the nominal 240 mm transfer. Loss of both receiver paths means the center of gravity crosses the chassis edge after only 85.13 mm. Current evidence rejects manual lifting, tilt, offboard separation and unguarded movement. A full fitted spare requires a safe handoff fixture, not just a charger.
6. Future swap or charging uses matched complete cartridges and the corresponding separately keyed charger. Require dry sheltered supervised charging within validated temperatures. Verify retention independently on both channels before removing support or closing access; check every enclosure and lead, manual off state, independent stop self-test and authorization before permitting a new dispatch. No auto-start on pack or wire insertion. Docking would require a qualified OEM charge interface, dual contact isolation, misalignment protection, thermal/fire assessment, safe parking and independent wake/recovery consent.
