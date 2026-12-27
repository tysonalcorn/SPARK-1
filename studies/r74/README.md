# SPARK-1 · R74 independent review

**Use the common S69 layout for dimensional review only.** The four six-tie wheel angles and the indexed hand tool can now be checked against consistent interfaces. No load-bearing fixture, rolling base, arm transfer or powered head has been qualified. No fabrication, purchasing, charging, operation or site survey is authorized.

[Open the reviewed geometry](GEOMETRY.md) · [Source hashes](sources.csv) · [Previous review](https://github.com/tysonalcorn/SPARK-1/tree/4ff7708cd9785135250228ce8b6aeca1cc68c560/studies/r73) · [Offline verification](GEOMETRY.md#offline-verification)

S69 retains the 629.7 × 630 mm footprint and 1,219.2 mm antenna height. Its full host study reports 2,337 vehicle parts and 19 separate workshop support parts. The modeled station keeps the sculpted pods, long arm, tray, cuff, camera and expressive eye. It uses F50 in a stationary configuration, two empty pack spaces, the EE73 panel and a tool held open at 34 mm. The mass account carries two battery allowances. The full host and its support assemblies are excluded here. Neither the supported bench study nor an open tool replaces the goals of independent gaze, continuous yaw and useful manipulation.

## What fits and what carries a load

| Interface | Independent result | Outstanding decision |
|---|---|---|
| [Six-tie angle](report/match74.txt) | All 174 station identities map to S69. All four angle shapes and 24 tie axes match. The reported 0.30 mm web is projected drilling separation. The actual cut faces on different walls are 8.3065 mm apart at closest approach. The sleeves approach to 0.50 mm inside the tube. | Obtain the actual wall section, grade, hole alignment, sleeve lengths and joint proof. The 0.10 mm radial allowance cannot take 0.05 mm opposing error plus 0.10° across 50.8 mm. |
| [Assembly order](report/sequence74.txt) | The stage table reports 140 early corridors clear and 16 of 24 late routes blocked. A separate test with housings installed blocks all 24 lower driver paths and all 24 head paths. An imposed 0.028 mm vertical shift binds eight pilot locations. | Require supported access and removal in the actual order. The two route counts cover different features. |
| [Detached tire](report/sequence74.py) | Straight outward movement meets the lip at 2.71 mm. A local detached Ø150 × 35 mm envelope clears the remaining station in all four cases by moving 40 mm toward the nearer longitudinal end and then 200 mm outward. | No positive wheel capture credit. This is a local static counterexample to relying on the lip alone. It does not predict full-body ejection. |
| [Indexed coupon](report/index74.txt) | At ±0.15 mm and ±0.5° the 7.6 mm bore passes 729/729 cases with 0.171 mm minimum budget. At ±0.5 mm and ±2° only 39 pass. A centered coupon still clears at 7° yaw. With both pin groups moving 0.28 mm in their bores, a 10° pose clears and the end shifts 5.90 mm. | Insertion does not establish orientation or restraint. Require a positive angular datum and independent retention through handover. Only the 7.2 mm case is included in the carrier assembly. |
| [Pin tools](report/socket74.txt) | The 11 mm outside, 8.4 mm inside gauge has 0.159 mm centered radial space around each nut. A 0.28 mm pin translation gives local interference at the old gauge center. | Following the pin center removes that conflict locally. Real sockets, grip, tightening and capture while changing pins are unproved. |

The [arm replay](report/reach74.txt) checks 565 kinematic samples across the tray, cable and three button studies. S69 reports 7,313 assessed pairs clear with fixtures excluded. The fixtures conflict with motion and battery access. The reported loss of elbow support leaves up to 8.99 N lateral demand without a reaction. No transfer between supported and free states has been shown safe.

At the tray, two pin-state changes take zero scheduled time. Reversal between opposing 100 mm/s chords would require retiming at the modeled speed cap. The button schedules imply peak accelerations of at least 23.5–25.6 m/s² for a smooth interpolation through these timed samples. The 0.30 m/s² used in the planning load calculation is not a bound on that interpolation. The times are lower bounds only. The cable stays still. The 500 g shoulder sensitivity changes from 20.68 to 16.32 N·m depending on whether old hand allocations can be retired.

## Drive and route decision

The retained B44 envelope has no established independent wheel capture or emergency brake. The [MTA WDD140E-BB catalog](https://www.mta-innovation.com/wp-content/uploads/2026/10/2026-10-22-mta-wheel-drives-WDD140x-BA_BB-katalogV45-EN.pdf) pages 114–117 distinguish this external-controller version from the integrated variant. The 48 V drive is listed at 6.24 N·m at 410 rpm, with 25 N·m maximum and a separate 24 V, 12 N·m holding brake. A 60 mm/s approach on a 140 mm wheel is only 8.19 rpm. The catalog point does not establish controlled duty there, independent retention or emergency stopping. Its different mount and 0.20 mm nominal shield allowance prevent substitution without further evidence. [Catalog and cost checks](report/choice74.txt)

[Contact replay](report/witness74.txt) uses the mechanical 137.447 kg growth case and imposed CG shift. These are sensitivity tests of a 70 mm radius wheel, separate from the S69 mass and wheel dimensions. Each graded path requires intact travel, hold and stop. The last column also requires stopping and holding with any one torque path free, while allowing the wheel to bear load. A seized wheel and loss of support require different checks.

| Profile at ±2% grade | Travel within 6.24 N·m | Intact including 12 N·m brake screen | Also after one free output |
|---|---:|---:|---:|
| Flat surface | 16/16 | 16/16 | 12/16 |
| 5 mm seam and ±1 mm offset | 8/32 | 6/32 | 2/32 |
| 31.75 mm gap and ±6.35 or ±12.70 mm offset | 0/192 | 0/192 | 0/192 |

Even granting unrestricted drive torque, contact and grip allow only 73/192 sharp crossings before the stop requirement. No sharp path satisfies all the single-output cases even with the torque caps removed. The larger simultaneous extremes are an engineering stress case using separate [U.S. Access Board elevator provisions](https://www.access-board.gov/ada/chapter/ch04/#40744-leveling), not measurements of a site. Counts are deterministic checks and do not estimate incident probabilities.

## Panel access

Moving only the two positive-Y monitor boxes down 8 mm removes two 551.07 mm³ lead overlaps. The [90 contact comparisons](report/monitor74.txt) recover 3.2 mm nominal clearance to the fixed lead and 4.2 mm to PD12. At +3.5 or −4.5 mm imposed error the respective clashes return. The four modeled [Phoenix Contact 2702375](https://www.phoenixcontact.com/en-us/products/safety-relay-module-psr-mm20-2no-1do-24dc-sp-2702375) cases now have two center elevations 8 mm apart on a common horizontal rail. Even the best single fixed clip offset for identical orientation misses by at least 4 mm on one pair. Confirm the actual clip, rail, access and lead datum. Face tangency cannot prove all four clipped in. Four wire bounds increase by 8 mm, two lack lengths and none is cut-approved. The supplier's typical relay delay does not qualify system stop time.

## Matched mass and cost

[Mass ledger](report/basis74.txt) · [Signed changes](report/cost74.txt) · [G73 references](G73/studies/g73/results/BOM.csv) · [S69 scope totals](S69/studies/s69/out/totals.csv)

* S69 gives **127.686 kg** before unknowns with the 0.500 kg test allowance removed. Pins and the small 7.2 mm coupon give 127.759 kg. Restoring the old 500 g instead gives 128.186 kg. The 6.105 kg loose supports exclude foundations and are separate. Six electrical rows total 2.151 kg. Collapsing their repeated term loses 1.931 kg.
* The article scenario is **USD 14,776.05–20,650.55 plus CNY 9,116 and GBP 15.12**. It includes the G73 four-station comparison of USD 1,157.71–2,370.21 and the CNY line once. The six-tie change against B44 adds 302 g and USD 72.38–184.88. Against the different S69 starting mount it adds 69 g and reduces USD by 149.44–216.94. Do not combine the deltas.
* The 109 open rows include shared, superseded and partly covered items. Outside the article, study tools, inspection, fixtures and test allowances add USD 1,198.21–2,774.21. Owner hours and unpriced components remain open. No complete purchase total or labor quote follows.
* The historical [S63 allocation](https://github.com/tysonalcorn/SPARK-1/blob/7352786667fd31b43c58b31fde31036fae55d931/studies/r68/S63/studies/s63/out/allocation.csv), [F50 parts](https://github.com/tysonalcorn/SPARK-1/blob/4ff7708cd9785135250228ce8b6aeca1cc68c560/studies/r73/L50/studies/l50/BOM50.csv) and [EE73 changes](https://github.com/tysonalcorn/SPARK-1/blob/4ff7708cd9785135250228ce8b6aeca1cc68c560/studies/r73/EE73/hardware/electrical/ee73/tables/changes.csv) are pinned references for the signed comparison. F50 replaces the older L42 allocation for this study only. No credit is taken for retiring unspecified palm hardware.
## Where the four studies meet

Three changes need a common drawing before another service assessment. [Check the corner connector](report/lead74.txt) and [the boot and driver handles](report/join74.txt).

1. The EE74 R39 elbow **replaces** the L51 control boot. Keeping both creates 1,466.07 mm³ of overlap. The arc meets the control cable at Z = 783 mm when the old boot is excluded. That contact face says nothing about the electrical termination, latch, slack or strain relief.
2. The inline mate intersects the two relay reservations by 1,375 mm³. The R39 replacement clears the final six case envelopes with 3.2 mm at the nearest housing. Increasing the bend radius to 43.5 or 50 mm causes 159.25 or 955.50 mm³ overlap with a final S69 monitor. Returning that monitor to the original elevation also clashes at R39.
3. The two relay boxes obstruct all six vertical M4 tool paths. Even with both relays absent, the S69 MM20_2 and MM20_0 boxes still obstruct the handles at 90° and 270°. Prove an accessible, independently supported sequence before closing the bay.

EE74 and L51 cite the same earlier 2,298-record host snapshot. L51 removes 27 records and adds 16, giving 2,287. Its [529 checked pairs](L51/studies/l51/integration51.csv) concern a sampled 170 mm rise after clearing the lower bay. This differs from the 2,337-part S69 vehicle. Three panel interface tables matched the EE74 references. The two local L51 package digests cited by EE74 differ from the final L51 files. That difference alone does not establish a geometry change. The local comparison here uses the actual final STEP solids, plus six relay and monitor boxes positioned using S69. No complete installed assembly is inferred.

## Head, gaze and support

* The [seat](report/seat74.txt) has 0.25 mm radial clearance at each interface but zero axial clearance under the shoulder. A 0.10° tilt alone produces 3.919 mm³ interference. In that isolated check, with the lower lock absent, 0.033 mm axial separation still binds and 0.035 mm clears. The tab binds at ±1.65°. Actual service tolerances remain open.
* The [bench table](report/limit74.txt) counts 1,368 records for 57 parts at 24 sampled positions. The gaps between samples reach 58 mm laterally and 35 mm vertically. Four long drivers clear before the plate. All four long and four short alternatives are blocked later. In the [point-support check](report/loads74.txt), loss of one roof point requires tension in 118/144 cases. Losing an entire rail leaves no way to balance the moment using only the modeled vertical reactions. No foundation, hoist or independent arrest is proven.
* The [eye study](report/eye74.txt) covers 1,323 nominal targets plus 88 intermediate center-only shutter positions. Four journals foul when offset just 0.01 mm. Gaze at ±12° and shutter at −3° or 93° also foul. Keep the camera, 56 emitters, shutter, expressive gaze, antenna and continuous yaw as requirements. The sample grid cannot establish a continuous sweep or optical privacy.
* A [work and energy check](report/limit74.py) at 1.204 rpm, inertia 0.037506465 kg·m², 4.95 N·m disturbance and 9° remaining needs at least 6.069 N·m of installed braking at 20 ms or 16.744 N·m at 40 ms, even with drive torque absent. At 60 ms the angular budget is spent before engagement. No actual output arrest has been demonstrated.
* [L51](report/budget74.txt) adds 195.036 g against F50 on matched assumptions. Low, planning and high mass cases are 5.846, 6.536 and 7.586 kg. Direct substitution alone brings the low S69 arithmetic to 127.881 kg before missing items. The separate 2.652 kg bench receiver is excluded. The stationary head includes USD 440.62 plus GBP 15.12 in price references, with 38 rows unpriced before allowances. The one-off scenarios run USD 2,270.62–5,677.62 plus GBP 15.12, excluding 22–27 owner hours. They replace the prior head allowance, increasing the corresponding cases by USD 201.85–601.85. The bench has USD 65.82 priced and 14 rows open.

## Electrical and consent limits

The [carrier](report/carrier74.txt) clears a 0.21 mm shell displacement at the screws. All 81 radial checks retain at least 0.2509 mm shank clearance. Eight washers foul if forced to follow the same 0.21 mm shift relative to the screws. With 2° pitch, two post clashes persist at 2 mm drop but clear locally at 5 mm. EE74 reports a 12 mm drop hits the rail. The supported host also obstructs seven sampled upper battery withdrawal positions and the charging approach. Retain all supports. No charging, battery removal or live exchange has been approved.

The [electrical screen](report/supply74.txt) leaves 8.695 W in the stationary case and misses by 1.66 W at higher demand. Nine of 18 endpoint cases are below the 4.75 V camera screen. The 0 °C source estimate allows 445.44 W at the voltage floor against 456.23 W requested. Fifty endpoint labels are preliminary. The stationary Pi core has USD 129.04 identified and the separate Computer Assist comparison has USD 682.20 plus EUR 258.82. Of 97 electrical rows, 28 remain open. Twenty references overlap S69 by USD 3,484.94, including both batteries. L51 also shares USD 165.86 with electrical head references. Count each line once and reconcile the optional connector kit before pricing.

The [permission table](report/consent74.txt) has 16 tethered run grants in one common failure with both proofs false and the workstation off. A lookup with retained requests through loss and return of monitor proof gives all three grants back without a demonstrated fresh command. Keep the host, power, display, input and capture links physically disconnected pending independent stow capture, reset inhibition, owner authorization, isolation and monitored cutoffs. The [analog video receiver](https://www.magewell.com/tech-specs/usb-capture-dvi-plus) has audio capability. An analog video source alone cannot prove silence. Verify microphone disable, backfeed, EDID, host enumeration and export controls. No protected-content bypass.

## Mission decision

The [36 energy cases](report/field74.txt) belong to a separate moving comparison with independent rails and 5% demand contingency. The supported S69 article has no demonstrated runtime.

| Mild case | Drive margin | Upper margin | First modeled reserve |
|---|---:|---:|---:|
| 3 hours mixed | −58.72 Wh | +45.22 Wh | 163.96 min |
| 4 hours mixed | −300.57 Wh | −159.65 Wh | 142.35 min |
| 24 rooms | −1,273.42 Wh | −1,237.96 Wh | 128.60 of 469.38 min |

The cold three-hour deficits are 215.62 and 111.68 Wh. No transfer between rails, autonomous charging or completed survey is assumed. Keep the full objective of autonomous planning, capture, quality and coverage checks across authorized rooms and floors, with a stop control and operator approval for export. Ordinary doors must close and latch normally. Elevators require measured clearances and controlled stops in both directions. No access bypass, emergency controls, blocked egress or propping. Report inaccessible rooms explicitly.

**Next decision.** Freeze the monitor mounting datum and the connector replacement in one host revision, then demonstrate unloaded tool access and independent restraint throughout each transition in that same model. Resolve wheel capture, braking, pack isolation and the indexed tool's angular freedom before considering physical validation. Existing stationary and mobile studies remain separate.
