# SPARK-1 EE42 | Matching a protected payload supply to a commercial base

**Hold. No base, drive, battery, charger or mechanical build is selected.** This digital study preserves the parked vehicle and canonical BOM. No physical fixture, assembly, cutting, ordering, test, live operation, approval to charge or software implementation. The 2.88 kWh bay design is deferred until the drive and power gates close.

## Decision for review

Separate the energy budgets. Investigate only OEM-supported, independently protected mobile bases with their own charger, stop and restraint. Keep the upper electrical system on a distinct protected source, subject to proof of clearance, load, charging compatibility, safe isolation and joint stop. Never pool runtime or connect the packs. No OEM reviewed has demonstrated the required loaded crawl, simultaneous step and gap, door contact and single-fault stopping.

* **Full mission.** The prior shared-source EE41 high case remained 743.75 Wh short at 2880 Wh. Its combined case had 323.46 Wh left and its 144 voltage cases all failed. R45 confirmed those results. A replacement OEM base owns its own traction, brakes, sensing and navigation. [Phase table](data/phase.csv) keeps all upper activity including repeated starts on the separate payload supply. The payload-only result below cannot be compared to the prior shared-source margin as a reduction in total energy.
* **First power question.** A 2400 Wh battery has a narrow 48.72 Wh payload-only margin at high use. Just 10 W more across the route costs 86.65 Wh at the source and overturns that margin. A 2880 Wh class source offers more tolerance at a 2.8 kg bare penalty. Neither Aegis candidate has established the required minimum loaded voltage. No physical bay release.
* **First mobility question.** If the 630 mm length is retained, resolve the short commercial bases' protected operating time, loaded aisle width, stop and sill limits with the real payload. The MP-400 numbers in G42 address an isolated level test envelope only. If the footprint can change, LD-90x merits comparison on endurance alone. Its published family guidance conflicts with routine sharp thresholds and slow gap crossing. No speed increase, safety-field reduction or mechanical brake substitution is proposed.
* **Useful dispatch change.** If an independently restrained location and verified shutdown path are available after retreat, the drive could remain off for the 55.10 minutes of review, authorized export and final shutdown. This conserves base energy without reducing coverage or requiring a human recharge. Keep the payload and all protections required during export powered. No benefit is credited where the base must remain awake or support the restraint. See [parked export](data/parked_export.csv).

### Energy and voltage result

The full mission is 469.38 minutes. Use 75% of nominal capacity for ageing, temperature and inaccessible energy together. Hold back 20% of that usable amount for dispatch, giving 60% of nameplate. Retreat is already a load. Leaving out the final reserve or adding a second battery without counting its carrier would overstate coverage.

| Independent payload source | Dispatch Wh | Combined margin Wh | High margin Wh | High +10 W margin Wh |
|---|---:|---:|---:|---:|
| N40, 1920 Wh | 1152 | +190.17 | −239.28 | −325.93 |
| N50, 2400 Wh | 1440 | +478.17 | +48.72 | −37.93 |
| N60, 2880 Wh | 1728 | +766.17 | +336.72 | +250.07 |
| LiTech, 2376 Wh minimum basis | 1425.6 | +463.77 | +34.32 | −52.33 |
| Ionic pair, 2592 Wh screen | 1555.2 | +593.37 | +163.92 | +77.27 |

These rows compare capacity at the **same assumed** NMC-like 42 V open circuit, 0.35 Ω lumped impedance and 1 V protection loss. The Ionic row is an energy comparison only. Its different voltage window invalidates a common electrical prediction. See [catalog and protection](power.md). The independent EE41 baseline already includes a 10 W allowance. The +10 W column raises that to 20 W total. The original independent 0 V loss cross-checks are 937.45 and 1355.37 Wh. Explicit series loss makes these 961.83 and 1391.28 Wh. High +10 W costs 1477.93 Wh and leaves the N60 only 19.67 Wh at 65% usable. The model solves I(Voc − loss − IR) = load on the low-current root at each event. It does not infer pack resistance, fault limits, state of charge, temperature, peak inrush or an actual discharge curve. No regenerative recovery is credited.

### Concurrent scanning and door contact

EE41 switches off the stationary scan premium for rolling intervals and keeps contact power in a separate phase. Both choices need verification. [Overlap sensitivity](data/overlap.csv) replaces moving scan and moving revisit power with the higher stationary value (+20/0.90 W). The model substitutes the actual scenario contact load for 0, 25, 50 or 100% of the 78.78 seconds of existing door crossing for each pass. It preserves the 30 seconds of initial contact and every restart. No time is added. The final scenario is an upper stress comparison at the modeled contact power, not measured demand or permission to drive with an extended arm.

| High +10 W and rolling scan premium, 350 mΩ | Payload Wh | 2400 margin Wh | 2880 margin Wh | 2880 at 65% usable, margin Wh | Two separate 1920 Wh payload starts meeting energy |
|---|---:|---:|---:|---:|---:|
| No sustained contact | 1510.01 | −70.01 | +217.99 | −12.41 | 14/14 |
| Quarter crossing | 1560.05 | −120.05 | +167.95 | −62.45 | 14/14 |
| Half crossing | 1610.09 | −170.09 | +117.91 | −112.49 | 14/14 |
| Entire crossing | 1710.18 | −270.18 | +17.82 | −212.58 | 13/14 |

For an entire crossing the 75% case requires 2850.30 Wh nominal at the assumed losses. Only 17.82 Wh remains above the protected reserve. Voltage falls to 38.25 V at 350 mΩ and 39.87 V even at 150 mΩ, below the 40 V planning floor. The weakest attended leg is 1.08 Wh short at 350 mΩ. Even split power therefore requires verified impedance, a qualified base, real concurrent load history and an energy contingency before choosing a battery. Do not relax the stop or the reserve to make the numbers pass.

### Base time is a separate condition

Treat published duration as a proxy for equivalent activity. Derating that duration by 0.75 × 0.8 is a conservative planning screen. Some OEM numbers already include cutoff reserve. The alternate 1.0 usable run retains the 20% independent reserve. Do not assert a measured time or multiply through different duty definitions. [Base table](data/base.csv) also gives a 48×30 reference for the 48 V platforms, 24×50 for MP-400, 24×30 for RB-1 and 25.6×72 cell nominal for LD. None of those ratings is an accessory allowance.

At full continuous-equivalent duty the robot would need 13.04 catalog hours. Treat rolling, turning, threshold, startup, restart and external arm or button contact as active. Remaining intervals have unknown relative consumption. For the high profile, 5.155 h are active, leaving 2.668 h at a lower possible duty. For combined the split is 4.375 and 3.448 h. The maximum remaining-duty ratio equals (rated hours × 0.60 − active hours) / remaining hours. A negative value fails even with zero draw during all remaining intervals.

| Catalog hours | Reserved equivalent hours | High maximum remaining-duty fraction | Margin at full clock | After independently secured retreat |
|---:|---:|---:|---:|---:|
| 6 | 3.6 | infeasible | −253.38 min | −198.28 min |
| 8 | 4.8 | infeasible | −181.38 min | −126.28 min |
| 10 | 6.0 | 31.68% | −109.38 min | −54.28 min |
| 12 | 7.2 | 76.65% | −37.38 min | +17.72 min |
| 15 | 9.0 | ≥100% | +70.62 min | +125.72 min |

In particular, an 8 h platform has only a 12.33% remaining-duty allowance on combined. A 10 h base would need to average no more than 92.04 W for the complete clock with a 1200 Wh battery. No auxiliary taps assumed. Jointly log charge consumed during occupied elevator waits, doors, false stops and localization before assigning a duty ratio.

### Scope and attended fallback

Retain the authorized three-floor, 24-room benchmark with six rechecks, three rides, 60 door passes, six car transitions, 111 restart events at 30 s each, 30 minutes hold, eight minutes retreat and one onboard 173.15 GB export at 60 MB/s. Crossings already include the 630 mm envelope. A two-second sill replaces part of the crossing. Different body lengths require route rework before comparable deployment. The same floor plus room stays one visit for reporting purposes even when rescanned. Require operator-scoped access, avoidance of people, unobstructed normal passage and relatching, no bypasses or emergency controls, quality gaps and inaccessible rooms recorded, explicit export consent and incomplete status on interrupted transfer. Preserve shutters, mute and physical stop. No capture, command, host operation or automatic reset.

[Attended](data/attended.csv) divides into two 12-room tours via a middle-floor station with four total rides, separate starts and retreats. Vary all seven revisit splits and long-hold placement. The base AND payload each start fresh for both tours. This is a planning assumption, not a guarantee that the base permits exchange. Powered time is 534.21 minutes. Longest leg is 5.564 h. Before the overlap sensitivity, at 0.35 Ω and a 1 V drop two N30 packs cover 14/14 combined payload cases but only 9/14 high. Worst high leg misses by 87.79 Wh. Two N40 packs cover all high legs by ≥200.21 Wh. A 6 h catalog base covers 0/14 high pairs at the reserved full-clock test, an 8 h one covers 6/14 and a 10 h one 14/14. These counts ignore voltage and all safety gates.

A single cold exchange, provisionally 20–45 minutes, gives 554–579 minutes only if both energy sources can actually be restored in that window. Otherwise add the longer concurrent recharge or both sequential charges plus taper, inspection and safe isolation. [Split](data/split.csv) reports an optimistic energy/charge-power floor. For high duty the N40 payload floor spans 1.15–1.63 h before taper and the manual’s advised 30-minute rest. All N30 charge calculations are sensitivities only. A spare payload does nothing to refill the base. No hot swap, automatic charging, blind restart or hands-free claim.

## Review files

[Sources, exclusions and stop gates](power.md) · [Inert inspection sequence](service.md) · [Comparison BOM](delta.csv) · [Reproduction](replay.md). All costs remain excluded. N50 and N60 with a single comparison charger give $979.98 and $1329.98. The attended N40 pair with one comparison charger is $1769.97. These are mutually exclusive US catalog subtotals without freight, integration, mobile base, base charger or protection. Charge compatibility remains unconfirmed. This original MIT engineering study contains numerical abstractions and links only. No supplier CAD or private history.
