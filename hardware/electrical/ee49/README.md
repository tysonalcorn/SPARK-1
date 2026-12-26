# EE49 · Independent low battery bays

**Recommendation for the next inert layout** — pursue the 629.7 mm G48 study with two independent BOOANT 13S 30 Ah modules. Keep the 714.4 mm D52/U48 assembly only as a voltage-margin comparison. No battery, drive, brake, charger, removal process or robot has passed qualification. Public BOM and parked baseline unchanged.

## Why the narrow option is worth testing

| Layout | Two bare packs | Kit reference | What changes |
|---|---:|---:|---|
| Earlier narrow C20 pair | 9.0 kg | $1,079.98 | Saves 3.5 kg and $210 vs the wide pair. At EE48's original 46 V comparison even 12 Ah on each side was short of the stressed 12.95/12.12 Ah demand. Different geometry required. |
| EE48 wide 52 V drive / 48 V upper | 12.5 kg | $1,289.98 | More voltage margin, two charge profiles, 107.467 kg prior reference. R51 at ±5° leaves 1.55 mm fixed-origin margin after allowances. The S47 moved key still hits two receiver rails, 1,022.53 mm³ each. |
| G48 narrow two 48 V modules | 12.0 kg | $1,299.98 | D on long edge and U flat. Costs $10 more than wide. Two matching 54.6 V charge profiles avoid a 58.8 V charger in this set. The minimum comparable fixed-origin margin is 15.90 mm. D on edge needs explicit manufacturer approval. |

U denotes the upper-body supply. D denotes traction. A 48 V B30 designation describes one option of an e-bike kit. No manufacturer outreach was authorized. The [source register](sources.md) separates documented option values, sample-test evidence and open manufacturer questions. Pack and holder prices exclude freight, tax, tooling, controls, guard fabrication, primary protection and unpriced safety hardware. Use only the [incremental comparison](delta.csv). Never add mutually exclusive options to one procurement total.

[Door screen](tables/door.csv) projects every original G48 occurrence box through an 812.8 mm straight opening with 25 mm allowances each side. Recentring would leave 48.53 mm per side at 5° vs 4.30 mm wide. Door hardware, moving leaf, sill, arm, braking and steering are separate. A 90° turn requests a larger area than a straight passage. No doorway or mobility approval.

G48 parked 105.242 kg, X9.22 Y−22.32 Z354.18 mm already replaces G47 bays and includes a roller change, a provisional 90 mm shoulder and conservative hardware. D49 adds a gross 118 g bracket allowance with the old harness and pad allowances retained. The reference becomes 105.360 kg, Z354.10 mm before unmodeled safety parts. Fork B would save under 1 g. A second 48 V regulator and a traction regulator packing proxy raise this to 108.49 kg with only 1.51 kg to a 110 kg comparison line. Those two locations are mass sensitivities only. Do not add L26's separate 6.162 kg stationary head a second time or apply its rejected 7.396 kg gear trial as an installed change. The parked and powered studies use different chassis and head records. No independent hub mass credit taken.

## Active use and the survey benchmark

Worst sampled stress per interval, in **Ah per independent supply**, using the narrow service sensitivity, hot 0.24 ohm phase assumption and higher L26 split95 challenge. Each supply has its own 15.6 Ah conservative target and 18 Ah comparison. No transfer of unused charge. These assume 65% or 75% of 30 Ah accessible before reserving a further 20% of the accessible portion. No assumption that voltage, health and current limits allow withdrawing that much.

| Duty | U | D | Interpretation |
|---|---:|---:|---|
| Warm mixed 3 h / 4 h | 9.87 / 13.32 | 7.06 / 9.54 | Charge screen only |
| Stress mixed 3 h | 13.35 | 11.33 | Remaining conservative budget 2.25 / 4.27. Stressed reserve peak can still fail. |
| Stress mixed 4 h | 18.19 | 15.45 | U exceeds both gates. Lower split50 still needs 16.87 Ah. |
| 24 rooms over three floors, one 469.38 min mission | incomplete | incomplete | Simulation reaches a source bound after 211.78 min. Even this partial draw exceeds dispatch. No runtime forecast from that cutoff. |
| Three authorized 8-room legs including delay and export | 18.56 | 12.21 | Fails both U gates. |
| Same field work with separate, opt-in desk review and export | 15.44 | 11.83 | 0.16 Ah U margin, cold sensitivity U16.15. Consent, completion and power remain gates. |
| Six delayed 4-room legs | 12.50 | 7.60 | More robust charge margin but five interventions. Two sets need about 924 min on the before-service schedule. |

A 3 W controller ambiguity is explicitly bounded. Baseline retains EE48's separate one-per-supply 10 W burden. A full additional 3 W for each of four controllers raises D stress 3 h from 11.33 to 12.12 Ah. Regulating D instead raises that estimate to 12.39 Ah. On the same G48 force trace a 52 V traction pack uses 10.49 Ah. That advantage leaves upper demand unchanged and does not restore the wider doorway clearance. For the heavier offset and drag peak, restoring the 20% reserve after three hours challenges the drive at 23.03 A vs the provisional 22.5 A screen. [Reserve](tables/reserve.csv) deliberately evaluates the same peak at 1.25 times withdrawn charge. No operational pass.

### One charger per supply

The R51 correction is confirmed. The earlier 679-minute estimate double-booked chargers. The old two-set schedule actually needs 715.23 minutes if ready by departure, 745.23 when charged before handling. The stricter new stress duty changes these times. [Queue](tables/queue.csv) lists every pack, protected charge window and next use. [Schedule](tables/schedule.csv) treats U and D as two independent stations, each with one plug occupied by at most one pack. Extra included chargers receive no credit.

* The desk split has 140.76, 152.76 and 182.76 powered field minutes and 58.10 powered desk minutes with D isolated. There are three attended stops. At 30 min per stop, 3.75 A effective bulk and 30 min taper per reused module, **two alternating pairs require 749.40 min** if charged before handling, or 719.40 as a departure-only lower bound. U2 waits 55.69 min for the U1 charger. With 3 A, 60 min taper and 45 min handling the before-service case takes 947.03 min.
* Three prepared pairs can reach the theoretical 624.38 min handling floor if U1 recharges after the first outing for desk use. Four prepared pairs reach that floor without recharge. Spare-only kit allowances are $1,299.98 per pair, plus unknown complete carrier and protective hardware. Each extra pair stays off the vehicle. One pair with attended removal and reinstallation takes about 1,482 min. None is an uninterrupted survey.
* Charger availability, a second attendant or safe times to service chargers, local authorization and the location of secure staging areas all matter. Return and restart allowances are already in the staged routes. Travel to a distant charger, thermal cooldown, inaccessible rooms and unplanned delays beyond the modeled phases increase elapsed time. Do not dispatch without independently proven retreat and restraint.
* A future authorized checkpoint must retain floor plus room identity, partial coverage, missed rooms and revisits counted once. Never mark a partial export final. Reverify location, motion clearance and user consent before resuming. No operator bypass, egress obstruction, automatic HID, capture on cable insertion or autonomous charging. A future dock needs OEM charge acceptance, dead contacts until verified alignment, dual isolation, reliable immobilization on power loss and supervised thermal fault response.

See [power and failure analysis](power.md), [assembly and service review](fit.md), and [replay](replay.md). A stationary head and a restrained inert cart can be reviewed separately. Neither proves autonomous survey.
