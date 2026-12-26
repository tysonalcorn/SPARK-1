# EE46A • G45 alignment, G46 working interface and corrected charge limits

**Hold all physical work.** Retain the EE46 H20 service cartridge only for inert design review. Preserve the independent drive supply requirement. No fit-qualified power source, startup, braking, charging, autonomous traversal, cold service or mobile prototype has been demonstrated. No purchase, external contact or public change. All geometry checks, calculations and scenarios are digital. No application software. This addendum supersedes EE46 estimates where capacity, charge timing and simultaneous peak loads differ.

## Interface for S46 and revised G46

The S45 frozen ZIP 1001bca6d9ec6d71f0aad27d09a0d36cc2be63f5812d411d5cbbf3d59cc34851 reproduces the joint input byte for byte. Its **63.038 kg** parked W45/B60 case carries the 500 g challenge only. The passive casters provide no braking or traction assurance. Keep it separate from both four-wheel options. The S46 integration is pending. Use INTERFACE.md for exact service boundaries and the original EE46 review for the staged support, extraction, protection and wiring holds.

Two G46 working versions were supplied during the study. Prefer **offset_roller.csv, offset_gauges.csv and offset_space.csv** for the later roller position X25.2, |Y|224.2, Z42. Snapshot rev-vehicle.csv SHA-256 7f0441f230c1c3a5278d111713941fdd6b3a0986932780be56cf6421f9e06c9b identifies this working version. All 2,010 assembled bounds match the revised gear substitution to 0.0001 mm. The initial 6.923 kg G46 hardware became 7.149 kg. With the prior unallocated floor allowance retained, the revised model reproduces **103.013 kg with shoulder 80 or 103.443 kg with shoulder 90**. Z differs by about 0.01 mm from the mechanical ledger because the 63 g pigtail moves by 16.5 mm here. The actual high load and release duty of shoulder 90 remain open. The catalog hub clarification would lower either mass by 0.128 kg if no distinct coupling is needed. No change to BOM quantity from a gauge.

The later 198 installed/tool to electrical component bounding comparisons have no conflicts, including the horizontal cartridge and clevis stroke. The bed itself extends below the requested Z248 service floor. It must be treated separately. The original tool-access failures belong to the initial hardware snapshot. This addendum does not validate changes to unrelated lower-body attachments. With the revised roller the same 22,831,114 grid checks still produce no conservatively clear pack positions. A single driven contact taking the drag raises the factored 6.35 mm lip demand to 25.57 or 25.75 N·m in the two retained-contingency parked models. Neither meets the 23.6 N·m catalog comparison. Rolling power and braking lack authorization independently of any capacity estimate.

## Which architecture and mass?

| Configuration | Middle parked kg | Interpretation |
|---|---:|---|
| G45 + S45, L22 and N40 | 100.608 | EE45 base mass plus 0.294 kg S45 |
| G45 + S45, L23 schedule and N40 | 100.990 | 0.382 kg schedule adjustment |
| EE46, same chassis and L23 schedule, H20 | 97.152 | −5.300 kg bare battery plus 1.462 kg net other equipment |
| Working G46 carrier and L24, H20 | 100.197 | Replace the 5.300 kg floor allowance entirely |
| Same, retaining unused floor contingency | 102.788 | Replace 2.710 kg of physical G45 metal only |

Every case has a 500 g carried object, 5 kg per wheel reservation and a **20 kg bay allocation including the unlocated traction source**. Do not add a 20 kg battery to these totals. Plate-only clearance cannot be used to declare that all lower components will fit, and a zero mass placeholder for a controller is unacceptable. The lighter initial G46 case gives away the 2.590 kg balance of the old floor contingency. The larger case preserves it in the old first moment. Those placeholders do not prove total mass, support strength, CG, arm brake or traction storage closure.

G45 and EE46 share byte-identical pod and access BREP/CSV inputs and support_mass.csv. The S45 joint snapshot hash is b62204d3262c0a17256b0520f5e95168b5c812062b4e3aaf031b062f19f9e0ad. After normalizing the index prefixes, G44 hand labels and USB_grip to top_handle, **1,949 bodies match in bounds and volume**. G45 has 36 additional bodies retired by EE46 and EE46 adds 75, giving 1,985 versus 2,024 parked bodies. Different proposals have different retention and converter arrangements. They must never be summed. Bounds and volume matching is not a full topological equivalence proof.

G46 is a **working snapshot**. Its zone changes the upper assembly to L24. Replace all 50 G45 drive parts in 1,992 zone entries with 68 G46 entries. The resulting 2,010 identities match the working vehicle.csv (SHA-256 26c49a2207408b102e4fc73fe7d02b7c1eb758ed05b27ee42e6a32553290df02), maximum bound deviation 0.00005 mm from CSV precision. The transverse tie coordinates in this captured version are X−124 and +108. Active wheel axes remain −202/+176 and Y±236. Use the working metal.csv **6.923 kg** including the two provisional 600 g rollers. Replace the old 4.655 kg head geometry with 6.076 kg L24 geometry. Keep existing allowances and shift the 63 g pigtails up 16.5 mm. No 3.5 kg reduction assumed.

**Mass exception.** The [Kendrion Servo Slim Line table](https://www.kendrion.com/fileadmin/user_upload/Downloads/Brochures_and_Flyers/Industrial_Brakes/brochure-spring-applied-brake-servo-slim-line.pdf) size 09 SL500/502 specifies maximum weight including hub 0.53 kg. The working K24 body already assigns 530 g plus 128.153 g for a steel hub gauge. Until a distinct custom coupling is specified, do not procure or count an extra stock hub. Tables keep the heavier gauge case and give a separate catalog-weight comparison of **100.069 to 102.659 kg**. Confirm the selected hub, connection method, real mass and moment. Do not claim a lighter production baseline from the correction. Catalog review file SHA-256 4061b3de62db96d27644fda3f1c36c05f835b48f0730e4ebddbac9b17ef64d79. The manual itself is excluded.

## Why motion stays blocked

- In the parked 6.35 mm lip comparison, the G45 load model on the H20 chassis gives 20.25 N·m with quarter drag and 24.23 N·m if one wheel sees the drag. The revised G46 working mass gives 20.61–21.23 N·m shared, **24.71–25.44 N·m concentrated**, versus 23.6 N·m at rating. Putting 70% on a corner gives 30.86–31.65 N·m even with shared drag. These are load screens, not a validated edge contact or hot crawl curve. Unloaded backup rollers receive no fault support credit. Do not infer a four-motor battery current by adding phase currents.
- With the G45 keep-outs and D24 preserved, no unrotated or transverse candidate provided an empty axis-aligned box across **22,831,114 integer-grid translations**. G46 repeats the same result with the additional ties and tool windows. This includes overlapping variants of the same trial. Search limits X±270, Y±158, Z35…195 mm. All body and service bounds are conservative. Curved voids, different bay limits, tilts, orientation permissions and submillimeter placements are outside the proof. Diagnostic D24 omission is disallowed. The G45 exact samples in conflicts.csv show why even the bare N10 at X14, Y0, Z133 fails, with 1.476 million mm³ in D24 plus two tool conflicts.
- The G46 installed gear reaches Z223. The moving cart begins at Z249, the fixed shoe at Z242.5 and offboard bed at Z216. The bed avoids the drive in XY. The simplified instruction to keep the entire operation above Z248 would be false. No seated electrical group bounding conflict was found against G46 gear, new drivers or G45 station tools in the 27 checks. The working mechanical tests nevertheless show **eight new driver and ten station tool conflicts** elsewhere. Require prior fixture-supported tool access, preserve D24, and prove full access before closure. No service approval. The EE46 516 inner-support-loss crossings, roll bind, unrestrained transfer and R20 cowl conflict remain.
- A smaller [Aegis ABL-048010P](https://www.aegisbattery.com/products/aegis-48v-10ah-lithium-ion-battery-pack-nmc-48v-lithium-battery) has 480 Wh, 2.8 kg and 5/10 A rated/max continuous. It leaves only 7.24 Wh on the four-hour warm drive-only case and misses the stressed 3-hour case by 68.42 Wh. The 10.51 A stressed illustrative sill demand exceeds its continuous maximum. It cannot rescue G46. Names, vendor evidence and price references for N20, H20 and GC2 remain in EE46. The 42 V current screen in traction.csv is an abstract path comparison. Do not apply it as an approved operating point to GC2, whose low protection is above 42 V. No OEM accessory power assumed.
- The 3,344 W four-rating example exceeds even the 2,912 W mathematical maximum for the 42 V, 0.2 V fixed, 0.15 Ω path. At 20 A only 776 W reaches the bus before conversion. The scenario rules out that concurrency. It does not establish an actual crawl demand. Require dynamometer data at 4.24 and 8.49 rpm, measured contact loads, stall, hot motor and brake duty, controller DC limits, partial contact, yaw, stop energy and a separately qualified braking sink. Change the lower architecture before allocating detailed electronics.

## Corrected power and mission evidence

The original 118 W warm arm coincidence was too low for the supplied L23 180 W peak. The 42 V case now includes 3 W of concurrent growth on each bus. The L23 180 W arm and yaw combination yields **39.701 V, 13.06 A**. At 240 W stressed it is **39.256 V, 16.03 A**. The old 40.011 V warm result cannot support release. With L24's 14 W nominal 24 V brake release, results fall to **39.633 V/13.52 A** and **39.185 V/16.50 A**. The latter requires 9.895 A on the 9 A hot arm branch. Only 4.23 W capacity remains at 98% of the 151.2 W HC rating, even before cold coil or supply tolerance. A 20% coil sensitivity leaves 1.43 W. Manufacturer nominal 14 W means 0.583 A at 24 V. No reduced PWM duty or coil release after loss of power is assumed.

Do not depend on the advertised 1.2 V upper voltage headroom. The pack manual warns of higher full-charge voltage. Require manufacturer identification of the exact charger and mains version, guaranteed max voltage, terminal protection, continuous temperature limits and usable Ah at the measured trip voltage. Neither the 10 A rated discharge nor the 20 A continuous maximum grants a surge or fuse coordination waiver. Reject unbounded inrush, charger-connected motion, uncontrolled returns and brake release without valid independent support. No clean shutdown, charger connection or motor operation has been authorized.

### Two explicit acceptance cases

Dispatch cap is **12 Ah** from 20 Ah × 75% usable × 80% dispatch. At 65% usability the alternative cap is 10.4 Ah. Compare constant source-voltage sensitivities separately. Never apply a second capacity haircut on top of either one. A genuine supplier discharge curve at load, temperature and end of life is missing. The L24 full-voltage spring comparison uses the 14 W brake during every moving yaw sample, stationary motor off only if mechanical holding is demonstrated, with all inherited moving seconds and no automatic gain from lower torque. It reproduces the 46 supplied future-profile spring_full cases before growth at 42 V. It does not qualify the brake, thermal behavior or controller. Use the unarrested charge.py case if no valid spring hold is possible, and preserve the motion hold in both cases.

| L24 conditional duty | Highest Ah at 52 V | Highest Ah at 42 V | Planning consequence |
|---|---:|---:|---|
| Mixed 3 h warm | 7.43 | 9.26 | Ah screen passes |
| Mixed 4 h warm | 9.86 | 12.28 | Low-voltage case fails |
| Mixed 3 h stressed | 10.99 | 13.72 | Low-voltage case fails |
| Mixed 4 h stressed | 14.61 | 18.23 | Both fail |
| 24 rooms uninterrupted warm | 24.07 | 30.01 | Both fail |
| 24 rooms uninterrupted stressed | 34.70 | 43.37 | Both fail |
| 3 × 8 warm, late delay | 10.33 | 12.86 | Low-voltage case fails |
| 3 × 8 stressed, late delay | 14.99 | 18.71 | Both fail |
| 6 × 4 stressed, late delay | 10.25 | 12.78 | Low-voltage case fails |

At the 52 V sensitivity uninterrupted upper energy is 1,252/1,804 Wh warm/stressed with **separate** drive energy 567/956 Wh. No installed drive pack or measured duty supports either. No mobility inference from upper endurance. The eight-hour target remains distinct from a three- or four-hour mixed session.

### How to count interruptions

The network of three linked eight-room legs includes one final export and all three ordinary elevator rides, not three copies of each. G45's standalone 235.46-minute outing repeats the global overhead on every leg. At 3 W growth and adverse holding, standalone warm/stressed upper demands 590.75/870.76 Wh for each outing. Three complete trips plus two 20-minute attended changes take 746.38 min. Keep that comparison for sites requiring return to a common service point.

Recharge time now uses restored Ah divided by effective 3.75 or 5 A with 30 more minutes, no credit during the final interval. The earlier 220.5 W rule incorrectly implied 5.25 A at 42 V. Aegis model conflicts and CV termination remain open. Time for charging is limited by the slower disconnected pack, assuming two separately approved channels with staffed chargers available on the relevant floors. Charge equivalent modeled drive storage only for schedule sensitivity. At 52 V and 3.75 A, L23 warm three legs or stressed six take **572.61 or 907.29 minutes**. Conditional L24 full coil gives **570.47 or 887.19 minutes**. With three precharged pairs the warm L24 alternative is 569.38 minutes. Stopped charge instead of exchange takes 884.66 minutes warm, and the future two-channel dock scenario takes 868.66 minutes. No return detour included. At 42 V the affected legs cannot dispatch under the 12 Ah cap, regardless of wait time. See g46_continuation.csv. Charging delays never cure a short individual leg.

Service needs a clear designated parking area, physical arrest and power removal, separately capped and keyed sources, proof that both buses are discharged, independent supported transfer and manual reset. No live change, shared return, bus tie, self-made cells, load under charger or unsecured battery. Resume only after operator-approved scope, room/floor checkpoint, relocalization, coverage checks and separate renewed privacy and export consent. No automatic action, software or physical operation is provided. The provisional $1,869.94 two-pair price is a comparison for four H20s and two chargers, not an order line or landed cost. No change to the root register.

## Reproduction

The snapshot folder pins original G46 mechanical CSVs and L24 comparison tables at this handoff. It contains no manufacturer drawings. Use the following four separate existing archives in order. The code checks their digests. CAD replay needs Python 3.11, NumPy and CadQuery 2.7.0. Enter this folder, then run

```
python -B verify.py
python -B verify.py /path/SPARK-1-G45-frozen.zip /path/SPARK-1-EE46-inputs.zip /path/SPARK-1-EE46-review.zip /path/SPARK-1-EE46-inert.zip
```

The first verifies stored result invariants. The second regenerates all output CSVs and compares bytes. check.py compares frozen G45 and EE46, model.py gives G45 loads, charge.py handles the L23 correction, mount.py covers provisional G46 bounds and loads, brake.py updates L24 using spring_full and offset.py replays the later G46 geometry. Inspect the exact input digests before combining with later mechanical revisions. G46 is a moving working study. Do not promote these results to a later assembly unless all affected checks are repeated.
