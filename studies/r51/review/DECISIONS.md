# SPARK-1 • R51 independent design decision

**Keep the 714.4 mm body as an unapproved study. Hold fabrication, lifting, service, purchase, charging and motion.** This review uses the frozen G47 vehicle and EE48 replacement gauges. It does not modify the parked S30 reference, certify a design or authorize field use.

## What the larger pods buy

The upper and drive supplies are separate. At the 46 V stress point, three hours needs 12.949 and 12.123 Ah. Two nominal 30 Ah modules each have 15.6 Ah of modeled dispatch capacity at 52%. The 20 Ah alternative saves 3.5 kg and $210 in reference costs but fails even the 60% screen there. Four hours requires 17.214 and 16.198 Ah, beyond the stricter limit. The three-hour result concerns available charge only. The unregulated bus can drop to 39.17 V against a 40 V floor, and the common peak can reach 9.17 A against 9 A. A 58.8 V fully charged drive source also needs its actual upper limits checked across loads and regeneration. No cross-charging or hot swap.

The modeled 469-minute survey needs 40.66 and 31.68 Ah. Three work legs and a separate attended desk interval reduce maximum segment needs to 15.025 and 12.558 Ah. Only 0.575 Ah remains in the tighter allowance. Two alternating pairs and one charger per supply take **715 minutes**, or 745 if fully replenished before handling, under the study assumptions. The original 679 minutes overlaps chargers. Four prepared pairs still require about 624 minutes and attended exchanges. None demonstrates uninterrupted autonomy. See [source and timing checks](power.md).

## What actually fits

[CAD replay](fit.txt) matches the 2,138 G47 occurrences, removes 32 components weighing 7.382 kg, substitutes one 33-part cassette weighing 8.092 kg, revises two retained parts and adds the lead gauge. The resulting **2,140 occurrences** include gauges. The signed accounting gives 107.467 kg at (+11.42, −12.82, 350.82) mm with 500 g task mass, including a 24.40 g panel adjustment without its replacement geometry. Cover trimming removes 10,667 mm³, with no credit taken for this in the signed additions. Slot protection and attachment remain undefined. The 2.533 kg to the study's 110 kg screen cannot be spent twice.

The extrema are 630 mm fore to aft, **714.4 mm wide at lid screws** and 1,219.2 mm to the mast. This adds 84.7 mm over S46. At 5° yaw in an 812.8 mm opening, projected occurrence boxes leave 4.30 mm beyond paired 25 mm allowances when recentered, but only 1.55 mm at fixed origin on the tighter side. At 6° fixed origin the allowance is short by 2.71 mm. These conservative projections exclude door sweep, tracking error, people, arm and side service space. No passage inference.

All 17 sampled straight withdrawal positions clear. The end check matches all 64 transfer solids. Five of six tilted cases interfere. At 0.25 mm lift the floor alone hits the bed by +0.184° in an isolated seated check. G47's original service stack has only 44/144 passing, including 72 height rejections. Its 150 mm tray depth is now 166 mm overall. The 128 clear G47 samples do not qualify the substitution.

**The parked tray has zero modeled lead-in clearance to the rear stop.** For a negative rotation about X through Y253, Z214, the floor corner at Y175, Z211 moves rearward by 3 sin(a) − 78 (1 − cos(a)) mm for angle magnitude a. At 0.35° this is 0.0169 mm. The CAD common volume is 0.536 mm³ at each stop. Treat the near-zero angular bracket in fit.txt as tangency detection at model precision, never as an achievable tolerance. The lead profile is tangent to the slotted deck at ±3 mm X displacement and interferes by 0.536 mm³ at ±3.1 mm. No edge protection or flex allowance is established.

The cassette is drawn 0.25 mm above the primary rails and 0.75 above backup rails. A clear sampled path cannot demonstrate transfer of weight. The seated-bed support polygon alone ends 85.13 mm into the withdrawal. With both external supports lost at 240 mm, gravity gives a 12.29 N·m overturning moment about the bed edge before any restraint action. The coupling shanks project 9 mm into 11 mm lugs, with actual thread runout, anti-runback, guided pitch restraint and foundation stiffness unknown. Provide positive lead-in and controlled handover into a supported, captive receiver before any inert shop trial. See [service geometry](service.txt).

## Stop conditions

- [Drive](drive.md) identifies an unretained backup roller on each side. Provide independently captured wheel supports and verify both seat and retention hardware across a single fault. The heavier pod takes a one-ear fastener estimate from 11.175 to 11.612 kN against an illustrative 11.6 kN. This small overrun removes nominal margin. At a 6.35 mm lip, 19.32–29.69 N·m straddles 23.6 N·m, with no demonstrated crawl rating or passive fault stop.
- [Arm](arm.md) confirms the 90 mm root substitution, with only 40.46 g of the +711.09 g rotating. One degree of rigid shoulder deviation puts the parked jaw 152 mm³ into the stored USB sleeve. Require restrained stow, independent fall arrest and a collision-free departure sequence. No powered plugging, human interaction or door use.
- Resolve independent retention and demonstrate a safe captive power-module architecture before deciding on wider styling. Compare the narrow design at the same depletion, temperature, phase resistance and workload. A smaller pack that fails the required duty or a larger pack that cannot be safely retained is unsuitable. Keep the head, battery, shoulder and brake changes separate until verified together.

