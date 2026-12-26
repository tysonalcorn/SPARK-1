# SPARK-1 EE43 • Keeping traction and payload power separate

**Digital review only. Retain the parked vehicle. No base, pack, charger, release for fabrication, workshop transfer or powered activity is approved.** All options below are mutually exclusive. [Evidence and ratings](sources.md), [inspection and CAD](service.md), [offline replay](replay.md) and [excluded estimates](delta.csv) accompany this decision.

## Decision

1. First restricted comparison should use the OEM platform in its standard configuration with no connected upper. Keep the G43 5 kg low mass as an inert sensitivity. An independent battery is unnecessary for a nonworking gauge. For a later 30-minute powered instrumentation comparison, **Hermes 48V on its own supply** has the strongest electrical screen if its actual protected accessory output, stop behavior and mounting are qualified. The MP-400 remains a candidate only for a level hall. The Apollo reference port falls short even for a half-hour comparison. No approved use follows.
2. For a full 24-room survey, keep **Hermes 48V with the OEM battery supplying only the base** as a rejected integration comparison. Evaluate the separate payload supply on its own merits. The OEM 50 kg rated load, raised controls, low sensor fields, arm loads, dynamic brake and sill performance still govern. No combined vehicle passes. Apollo merits a separate CG-limited study. Keep both traction sources isolated from the payload in the full comparison.
3. [BOOANT B60](sources.md) is a size and weight lead. The listed 2,880 Wh case removes about 4.1 kg and 72 mm of width versus the previous N60 in product order. A vertical fit concept leaves glove space only with an offset connector and two skins removed. Real orientation, casing restraint, electrical headroom, cold exchange, chassis and functional tray packaging remain unresolved. Do not change the purchase list. Carry the nameplate condition and the adverse cases together.

## Current L21 decision • overrides the light-head hypothesis

**No Hermes and pack combination qualifies.** Use the [current substitution](results/l21-hermes.csv) first. The [L20 study and hypothetical 3.5 kg reduction](results/hermes-carry.csv) remain separate design sensitivities. Replace only the R46 head with 715 L21 entries, six fasteners and leads totaling 7.233 kg. Retain 10 kg at Z450 for unresolved hardware, one protected pack centered at Z460 and 0.50 kg carried at Z930. No extra controller outside that allowance in these three rows. All 84 substitutions reproduce the provisional G43 high mass-moment results. Use the high Z bound for screening. Static accounting cannot qualify arm dynamics or braking.

| Pack | Gross kg | Maximum bare Z mm for Z300 | Total upper-bound Z mm at provisional Z103 | Additional reduction at Z940 |
|---|---:|---:|---:|---:|
| N40 | 100.29 | 88.19 | 308.86 | 1.39 kg |
| B60 | 101.69 | 84.46 | 310.94 | 1.74 kg |
| N60 | 105.79 | 73.53 | 316.72 | 2.76 kg |

G43 reports a bare Z103 and free pushing after shutdown for H5M11-R148V. See the [exact manual version and evidence limit](sources.md). The comparison uses Z300 as a project screen. For B60 and the same upper hardware, the 10 kg of open items would need to average Z338.76 or lower to meet it, below the nominal top of the OEM body. Lowering only the pack would require a bottom at about Z296 mm. The vertical access gauge solves neither constraint. Treat shutdown as loss of restraint. Require verified independent containment, explicit OEM load planes, reaction and stop data before further body integration. No automatic restart or energized battery handling.

[L21 drive thermal sensitivity](results/l21-thermal.csv) applies to the stationary chassis-mounted yaw winding. At 1.65 N·m it needs 1.422 Arms and dissipates 16.33 W cold copper. At 5 rpm and 90% drive efficiency this adds 19.10 W when not already included. If energized only during 1.30 h of scanning and revisits, the optimistic N60/B60 upper-only margin falls to +67.95 Wh. Extending to the 5.155 active hours gives −9.60 Wh. Multiplying winding resistance by 1.30 and assuming 85% efficiency gives −46.97 Wh over active time. The separate 10 W overlap sensitivity gives +7.28 Wh only if that much of the existing budget genuinely pays for yaw. No overlap is banked. The full-time case stresses headroom, without suggesting continuous rotation. The original +93.81 Wh therefore represents **no additional yaw demand**. These mission sensitivities cannot resolve the torque failure at the 25% thermal point, 1.45 N·m against 1.65 N·m. Bench qualification is required for installed heat rejection, actual holding current, loss of restraint and joint motion. Keep the head locked.

## Separate clocks and budgets

The [phase sheet](results/phase.csv) retains 469.38 min over three floors, 24 unique rooms, six revisits, 60 door passes, three rides, six elevator crossings, 111 restarts of 30 s, a 30-minute delay, eight-minute retreat, five-minute review, one authorized 173.15 GB transfer at 60 MB/s, and isolation. A two-second lip interval is included within each traversal. No extra crossing time. 75% usable accounts jointly for aging, cutoff and temperature. Hold 20% of that back at dispatch, giving 60% of nominal. A separate 65% usable test leaves 52%. Retreat is already in the itinerary. No regeneration credit.

Each trip retains user-authorized scope, separate floor and room keys, planned rescans, obstruction and missed-room reporting, normal closure and relatching, unobstructed exits, no lock or emergency-control bypass, operator stop and explicit export consent. Interrupted export stays incomplete. This is a design benchmark with simulated consumption. No field access, application logic or sensor capture.

| [Payload case](results/totals.csv) | Output Wh | Peak W | Prior direct path Wh | With extra 90% regulator Wh |
|---|---:|---:|---:|---:|
| Restricted cell, 30 min | 87.11 | 240.00 | 92.83 | 103.63 |
| Combined | 909.74 | 230.00 | 961.83 | 1072.74 |
| High use | 1303.90 | 290.91 | 1391.28 | 1553.48 |
| High plus rolling scan, sustained contact and 10 W | 1586.24 | 300.91 | 1710.18 | 1912.19 |

The last case keeps full modeled arm contact throughout each door crossing in addition to initial contact. Moving scans and revisits receive stationary scan power. Adding 10 W raises EE41's original 10 W allowance to 20 W total. No time extension or motion permission. EE42's independent payload watts already include local loads and conversion allowances. The extra regulator is a new upstream stage for the whole payload. Compare either the direct or regulated column. Both use 42 V open circuit, 350 mΩ lumped path and 1 V series loss. Do not sum the columns. [Payload sensitivity](results/payload.csv) uses 85, 90 and 92% conversion and 150/350 mΩ. The listed 52 V H20 uses the same per-cell open circuit stress, 45.23 V. These are assumptions, with no inference of actual internal resistance or discharge curve.

### Traction energy only

| OEM candidate | Stock battery comparison | Dispatch | Stress base demand | Base margin | At 1.5× active W and +10 W throughout |
|---|---:|---:|---:|---:|---:|
| Apollo 2.0 | 705.6 Wh conditional | 423.36 Wh | 298.67 Wh | +124.69 Wh | −69.52 Wh |
| Hermes 48V | 1317.12 Wh | 790.27 Wh | 404.98 Wh | +385.30 Wh | +147.27 Wh |
| MP-400 | 1200 Wh | 720 Wh | 778.66 Wh assumed | −58.66 Wh | OEM duty unknown |

Use the exact G43 [comparison](results/crosscheck.csv) for Apollo and Hermes and the [extended sweep](results/g43-energy.csv) for extra loads. Stress runs 5.155 active hours at 45/62 W and 2.668 other hours at 25/32 W. Includes contact and restart demand while active. The 14/16 h OEM clock comparisons, with the same planning reductions, leave 34.62/106.62 min at full clock. Time and watt-hour comparisons are parallel screens. Never add their margins or transfer the surplus to a second pack. No measured crawl, thermal or braking inference. The G43 active-wheel, brake, contact and torque holds remain in effect.

[MP-400](results/oem.csv) has no confirmed demand curve. An illustrative 120 W active and 60 W otherwise misses by 58.66 Wh. At 120 W active it would need ≤38.02 W otherwise. The OEM clock screen leaves six hours versus 7.823 needed. Even after optional independent restraint and base shutdown for the final 55.10 minutes it misses by 54.28 minutes. Keep all necessary safety and privacy functions powered throughout. Do not rely on early base shutdown.

### Restricted comparison

The 30 min screen uses a single 2 m straight interval at 60 mm/s, 180 s boot, 300 s localization, 900 s of stationary instrumentation load, one 30 s restart, 236.67 s hold and 120 s shutdown. Zero door work, elevator use, autonomous surveying, host or arm activity. The envelope is arithmetic, including the scan-equivalent load. No test was performed.

* Nominal cell loads are 13.85 Wh for Apollo and 18.03 Wh for Hermes. A hypothetical protected 90% accessory path would draw 266.67 W during the 30 s restart. Apollo's 235 W conditional allowance misses by 31.67 W and even a 240 W interface misses. The MP-400 5 A terminal fuse is no basis to attempt this.
* Under the published Hermes ratings, a shared cell comparison would consume 114.81 Wh including the base and leave 675.46 Wh dispatch. Require explicit approval for concurrent port load, insulation, transient and stopping response. That shared case misses the **full stress mission by 1377.19 Wh**. Keep it separate from the independent-supply study.
* N20 and H20 merit only detached upper comparisons. Their bare masses of 5.3 and 5.8 kg already exceed the 5 kg low test load. N10 plus the regulator leaves just 0.8 kg for all other gear and misses nominal current. None is a drop-in for the 5 kg trial.

## Why the narrow pack stays conditional

The [R46 reconciliation](results/narrow-energy.csv) reproduces a **low-loss objective** at 42 V, 150 mΩ, 0.2 V and 1 W. The 1634.19 Wh stress demand leaves +93.81 Wh on a 2880 Wh label and −194.19 Wh on 2400 Wh. This requires ≥70.93% actual usable before the reserve, a 40.687 V modeled minimum and an independently qualified path. At 70% usable the 2880 Wh result is −21.39 Wh. At +12 W continuous the 75% result is −4.13 Wh. At 350 mΩ the low-loss result is energy-positive but only 39.097 V, below 40 V. No credit for an unproven blocker.

A 90% whole-payload regulator yields 1912.19 Wh from the source at 350 mΩ, requiring 3186.99 nominal Wh. The 2880 Wh label misses by 184.19 Wh. Even 92% at 150 mΩ misses by 78.79 Wh. The [break-even screen](results/required.csv) calls for an unverified 18.70 W reduction in **every** interval at 90% and 350 mΩ. Retain the load assumptions until measurement. Even ideal conversion requires at least 2643.73 nominal Wh. Investigate direct wide-input equipment with selective regulation to conserve the energy margin. Critical loads still need independent overvoltage protection.

## Earlier R46 sensitivity and two-outing reconciliation

The [R46 upper ledger](results/hermes-carry.csv) supplies the initial head comparison only. Re-sum 1,100 R46 non-pack mass terms (19.965 kg), take the larger moment for each part, and add 10 kg at Z450 to cover missing items just once. That allocation must absorb all electronics, cabling, power protection, conversion, mounts, arm arrest, hand, real panels and fittings omitted from the ledger. Also check 15 kg. The R46 shape and location proxy is unvalidated on Hermes. Z300 is an engineering comparison, with no known Hermes moment approval. No downward movement of the shoulder or crown is assumed.

| Upper supply | Flat case mm | Litres | Gross with 10 kg allowance | After hypothetical −3.5 kg at Z940 and +0.5 kg at Z930 | Highest permitted base Z if battery center Z460 |
|---|---|---:|---:|---:|---:|
| N40 | 300 × 171 × 144 | 7.39 | 101.06 kg | 98.06 kg | 111.26 mm |
| B60 | 300 × 175 × 150 | 7.88 | 102.46 kg | 99.46 kg | 107.52 mm |
| N60 | 313 × 247 × 148 | 11.44 | 106.56 kg | 103.56 kg | 96.59 mm |

Z460 is an unproven **flat** target. The B60 bottom would be Z385, just 28 mm above the nominal controller-excluded Hermes height. At the plausible higher flat Z555 the base limit drops to 87.73 mm. The upright Z630 concept drops it to 72.11 mm. A tall Z460 configuration would penetrate the nominal deck. The horizontal withdrawal study cannot establish low placement. Without a lighter head the B60 carried case at Z460 needs a base at or below Z70.19. Seek a base CG range, continuous and transient moment curves and an approved low load plane first. The 3.5 kg reduction remains a design challenge. The L21 substitution above saves 1.273 kg.

[Path losses](results/hermes-thermal.csv) average 6.13 W with 10.74 W maximum for the direct target, 15.84 W with 29.53 W maximum for inherited losses, and 41.67 W with 69.47 W maximum using the additional 90% stage. The regulated peak divides into 27.22 W lumped resistive loss, 8.82 W fixed drop, and 33.43 W regulator loss. Battery and wiring resistances are unseparated. These are additional losses, not total bay dissipation or a temperature prediction. Peak running currents of 7.42–8.82 A cannot qualify inrush or fault protection.

[Two 12-room outings](results/hermes-split.csv) retain one export and one delay, four total rides, separate staging and restarts, six revisits split seven ways with either delay location. Cross-check all 28 independent R46 split margins and voltage floors. At 534.21 powered minutes, **two N40 starts** leave +48.58 Wh worst-leg under the low-loss assumption. The inherited case has −1.08 Wh at 38.25 V, and the additional regulator gives −136.97 Wh at its input minimum 37.91 V. The uninterrupted stress profile misses a single N40 by 482.19 Wh even at the target. Hermes on one OEM charge has +238.25 Wh for steady 62 W throughout both legs and +64.10 Wh for the 1.5× active plus 10 W case with normal idle. Exclude cold handling time only if secured and off. Budget any standby draw and reinitialization separately. One attended exchange costs an estimated 20–45 extra minutes. Two $839.99 units and one charger give $1,769.97 conditional before handling gear. This uses only **one** of the two spare units in the three-start comparison. Never sum these alternatives. Neither establishes autonomy or a safe removable cartridge.

## Attended fallback

Three separate eight-room outings start and finish at a station on the first floor. Four total rides allow a round trip to each upper floor. Model 480 s staging per outing, fresh initialization and retreat, one 30 min hold, two added restart events per outing, all six revisits distributed among the three floors, and final export once. [Example](results/example.csv) and [all 84 arrangements per pack](results/attended.csv) retain 568.21 powered minutes. Two operator interventions of 20–45 minutes would make 608–658 minutes if safe pack handling and adequate base energy are available. No validated service time. Unswapped OEM base reference consumption totals 358.90 Wh Apollo or 486.27 Wh Hermes before additional dwell. Swaps assume independently secured and fully shut down equipment. Add any necessary base restoration separately.

At 90%, 350 mΩ and 1 V loss, three fresh N40 payload starts meet energy in 84/84 with a worst leg margin of 55.95 Wh. Three fresh N20, H20 or G21 starts pass 0/84. The N40 option requires two separate spares, one pack on board, and usable certified protection and lifting support. Its $2609.96 catalog comparison counts three $839.99 packs and one $89.99 charger. Real service, charging and voltage qualifications still fail or remain open. The three-outing route requires attendance and is not a full autonomous result.

All [26 cost rows](delta.csv) are excluded, including alternatives, reused references, spare comparisons and unresolved scope. No change to the published register or main repository.
