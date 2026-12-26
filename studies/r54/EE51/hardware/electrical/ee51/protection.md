# Power tree and qualification boundaries

Conceptual interface drawing. Two independent energy sources remain on either architecture. No net in this drawing implies approval for wiring or an available safety function.

```text
 D pack and charge lock                        U pack and charge lock
  |  independently protected output             |  independently protected output
  |  DC source fuse and service isolation       |  DC source fuse and service isolation
  |  monitored precharge / two NO cuts          |  monitored precharge / two NO cuts
  |  voltage witnesses both sides / bleed       |  voltage witnesses both sides / bleed
  +---A CA-D 20 A supplementary                 +---A CA-U 20 A supplementary
  |    +---- RSD500-C-24 at 26 V                |    +---- RSD300-C-48 arm
  |    |     local dump, OVP, axle disconnects  |    |     own dump, arrest, OVP
  |    +---- TEP-4815 at 24 V                   |    +---- TEP-4818 at 48 V yaw
  |          STO logic, supervision, brakes     |    |     own dump, brake, OVP
  |                                             |    +---- retained 24 and 5 V branches
  |                                             |          logic, sensors, survey, head
  |                                             |          host assist physically open
  +---B ESX-D1 / ESX-D2 alternative              +---B ESX-U1 / U2 alternative
       each to one 26 V axle + own 24 V              U1 arm, 5 V, fixed control allowance
       protected electronics and brake               U2 yaw, HC and yaw brake
       never tie the outputs                         separate returns and signal isolation
```

A uses a shared D regulator feeding independently interruptible drive branches. B has two independent inputs after the D source disconnect plus two after U. Neither a single enable nor a network message suffices. Loss of a drive side must force a coordinated independent stop. A monitored hardwired safety chain has to remove torque permissions on all axes and remove brake release in a verified sequence even with one failed switched path. Loss of supply must leave independent mechanical restraint. No such balanced system has passed G49.

## Why the shared trial advances only as an inert assembly

[Protection](tables/protection.csv) uses 40 to 54.6 V just upstream of the supplementary device and a 40 V minimum downstream design boundary. Currents below include the protector drop. Hot comparisons use 88% D central or 82% paired, 82% auxiliary and arm, 81% HC and 80% yaw-brake path. Only nominal efficiency values are supplier typicals.

| Hot case at 40 °C | One CA path per pack at 40.5 V | Two ESX per pack at 40 V |
|---|---:|---:|
| D 395 W drive plus controls | 16.30 A | 9.18 and 8.17 A |
| U with yaw moving at 95 W | 16.54 A | 9.44 and 7.32 A |
| U with 196.8 W yaw scale | 19.62 A | 9.44 and 10.44 A |
| U with 240 W yaw fault | 20.93 A | 9.44 and 11.76 A |

At 40 V upstream both schemes fail the 40 V load criterion. Use the same-voltage rows for comparison. The 40.5 V examples make the protection drop visible. A 20 A CA has only 0.38 A room at 40.5 V with U near full scale. At 40 V before the breaker and 240 W yaw, the current can exceed breaker continuous rating while remaining below the provisional 22.5 A system target. Neither case allows a safety claim. Simultaneous D and U currents load different packs and still heat the same compartments. The conservative heat screen at 40.5 V adds about 92 and 143 W of conversion losses at coincident load before cable, protective contacts and electronics output heat. Reject stationary peak assumptions as continuous airflow ratings.

B's split banks have 9.6 A per 16 A protector in a group at 40 °C versus 12.8 A solo. The grouped U side fails even when both total inputs are below 22.5 A. A 230 W axle request cannot be served by a 216 W unit even though the other axle is lightly loaded. Four clear separated locations have not been found. The dual auxiliary feeds must each power their own controls. Never parallel their outputs. The second auxiliary's extra idle loss, cooling and interlocking remain unresolved. Energy figures for split are therefore optimistic.

[Regulated output](tables/regulated.csv) checks terminal error, allowance for ±0.04%/°C, trim, ripple and cable loss. D at 26 V with 1% trim error, 30 °C rise and 1 V cable drop falls to 23.718 V. Limit the total cable drop, verify transients and select drives against the actual range. The 80H analog needs 44–52.8 V. A raw 13S pack is unsuitable at both extremes. At 196.8 W a 48 V TEP leaves only 19.2 W rated margin before derating, 4.32 A at 45.53 V. Confirm continuous, transient, regenerated and brake currents under all poses.

[Thermal](tables/thermal.csv) shows at 395 W one shared D unit rejects 29.73 W at 93% and 53.86 W at 88%. For TEP yaw at 82% and 40 °C ambient, total case-to-ambient resistance must be at most 1.74 K/W just to stay at its 115 °C maximum. Auxiliary requires 1.99 K/W. The quoted typical 6.1 K/W cannot be used to assume success. The extrapolated temperature rise is a rejection screen. No credit for a shared heat plate or fans before hot chamber, blocked airflow, fastener preload, isolation and battery-compartment temperature checks. Use lower design temperature limits than semiconductor maxima and enforce the pack charge limit separately.

## Independent safety gates

| Condition | Required disposition and evidence before hardware consideration |
|---|---|
| Wiring short before disconnect | Require protected OEM pigtail, covered and anchored source fault fuse close to each output, actual maximum short current, DC interrupt, selectivity and let-through versus cable, holder and connector. LP-CC-30 and USCC1 remain comparison only. Nominal BMS labels do not establish cut energy. |
| Startup, welded precharge, loss of limiter | Disable all converter loads, independently sense voltage difference and rise time, reject stuck-open or stuck-closed behavior and latch faults. [RC bound](tables/inrush.csv) is ideal only. With 5 mF at 54.6 V stored energy is 7.45 J. A 22 Ω path would see 135.5 W if stuck. Even 0.2 V closing mismatch into 8 mΩ implies 25 A. Neither the 30 A typical D startup nor 45 A typical arm startup is acceptable without verified limiting. Include internal converters, downstream capacitance, fuse I²t, EMI and each startup/restart overlap. |
| Fault current or device auto-retry | CA delay 12 at 25 °C from cold in the specified posture can hold 25 A for 0.5–6.5 s. Do not credit a fast trip at 22.5 A. An ESX can limit at up to 21.6 A per 16 A circuit, so paired limits exceed 22.5 A. Require independent pack-level current sensing and interruption with error, latency, common-cause and failed-short analysis. No output restarts on BMS recovery or regulator auto-retry. |
| Motion and energy return | Local dump must remain on the affected load side when the pack or controller is interrupted. No pack charge acceptance assumed. [Transient bound](tables/regen.csv) at 930 µF from 50 to 52.8 V gives only 0.134 J, about 0.68 ms at 196.8 W. A 30 V, 4.7 Ω shunt initially takes 191 W, below a 395 W D challenge. The 930/3700 µF numbers are output-capacitance limits or sensitivities, never measured bus values. Resolve overvoltage if chopper or cable opens, if dump overheats, or if a regulator fails high. TEP 115–130% OVP can exceed the yaw ceiling. Never use it as sole protection. |
| Independent interruption | Verify two positively monitored interruption paths, feedback against a welded power contact, residual voltage, manual re-enable, stuck sensor, common wiring loss and no unsafe motion upon power loss. Preserve STO where supported, independent gravity and yaw arrest, passive support in every exchange state. P115 is an excluded mass comparison without contact feedback evidence. |
| Conductors and returns | D and U marked physically distinct on both ends, matching factory key and contacts only. 10 AWG copper main is a sizing starting point, subject to actual lead lengths, hot bundled ampacity, connector temperature, source fault and fuse let-through. 35 mΩ total service and 60 mΩ adverse are loop hypotheses including terminations. At 20 A these give 0.7/1.2 V and 14/24 W. Measure separately including branch drops. Keep power conductors paired, guarded strain loops and separate redundant channels. Verify protective bonding, chassis dielectric, isolated data and no cross-feed through communication ground, host or charge connector. |
| Standby and export | Only after mechanically proven stow can the arm power branch de-energize. Keep emergency stop, independent supervisors, privacy shutters, hard mute and visible capture state, bump, cliff, ranging, IMU, encoders and obstacle coverage live in every operating state. Preserve wired yaw data and separate power rotary qualification. Ordinary host-authorized display/HID/export remain opt-in, separately isolated and disabled on connection or fault. No motion while tethered. |
| Charging and thermal fault | Each original pack has a matched factory charger. Verify region and approvals, XT60 polarity, contacts, charger termination, cell balancing, charge lock, independent temperature protection and secure ventilated station. A charge plug mechanically excludes operating power. Never mate under load or use a generic adapter, bypass BMS, join packs or charge unattended without qualified docking. |

All of these are future evidence requirements. No high-energy test, live host, energized motion, fabrication or purchasing is authorized.
