<!-- SPDX-License-Identifier: MIT -->
# R71 · Can each module move, stop and come apart?

**Digital research only. These alternatives fail important checks.** No fabrication, procurement, power, field use or autonomous operation is approved. The parked S30 reference and canonical BOM are unchanged. The eight [original STEP views and replay instructions](GEOMETRY.md) show local parts and failure examples. They do not constitute an assembled robot.

The design target remains 629.7 mm wide by 630 mm long, with 1,219.2 mm to the antenna tip. Retain the sculpted pods, one long folding arm, tray, independently expressive eye and camera, continuous head rotation and consent-controlled computer interface. The mission still includes authorized rooms on multiple floors, ordinary unlocked doors, elevator transitions, scan quality and coverage, reporting missed areas, an operator stop and approval before export.

| Study | Useful finding | Decision |
|---|---|---|
| [G70 wheel](report/key71.txt) | All 139 internal overlap checks clear at rest. A 0.10 mm outward motion traps the key against the rim or shaft. | Reject this assembly. Require a real assembly path, retained torque path, independent braking and controlled recovery. |
| [S66 hand and door](report/return71.txt) | The shorter wrist reaches its 5 Nm screen at 3.03° combined load. The rear roller overlaps the closing leaf by 266.775 mm³ after 10 ms. | Retain the wrist for study. Reject both telescope arrangements. |
| [EE71 separate supplies](report/packs71.txt) | A conditional three-hour T51 case has 15.07 Wh of traction margin. A 469-minute survey model reaches upper reserve after 124.48 min. | Investigate independent noncritical loads. No sustained mission, automatic charging or live swap credit. |
| [L48 rim drive](report/neck71.txt) | Direct pickup exceeds 25 W. The 33 ms brake engagement case reaches 10.23° for one impact and 11.31° for the larger pulse. | Keep L42 as the stationary comparison. Continuous yaw still needs a rated load path, restraint and stop. |

## Wheel assembly and stopping

The exposed wheel entries in [the removal table](G70/studies/g70/results/approach.csv) test the surrounding chassis. All 164 exposed positions clear that test. The [wheel generator](G70/studies/g70/wheel.py) cuts the same finite pocket into both solids. Its 17 mm key has no axial exit. With the key on the shaft, 0.10 mm of withdrawal gives 1.771 mm³ of rim interference. Carrying it with the rim gives 2.009 mm³ at the shaft. The same issue occurs at all four positions and in the extended bearing alternative. A future design needs an independently retained joint with an unobstructed assembly sequence, adequate engagement and verified fit under load.

[Reaction calculations](report/load71.txt) match 200 cases. Under the 863 N edge-load challenge a missing tie produces 13.11 kN against 11.6 kN assumed proof. The alternative bearing nose has only 0.00183 mm of modeled face margin at the center. A 2.22 mm shift toward the tread edge consumes it under the same thermal and build assumptions. Bearing fit, housing flexibility, the release gap and tire displacement require evidence.

[Sharp-sill checks](report/sill71.txt) solve rigid contact equilibrium independently across a 31.75 mm gap. Only 5 of 192 cases permit the modeled travel and subsequent hold and drag after any one wheel loses torque. All five require a 6.35 mm downward step, 2% uphill grade and assumed uniform friction of 0.8. In a separate finite-spring grid with a right-front fault, none of 192 pass. These samples do not qualify an elevator or include impacts, steering scrub, tire displacement or seizure. A fault requires a controlled stop, secure hold and supervised recovery. A third-party static brake rating alone cannot establish those outcomes.

## Contact and escape

S66 models one authorized push trace with 1,607 samples. [The 40 aligned trials](report/transfer71.txt) assume an open leaf. Every original stopped exchange exceeds 40 N. Moving each roller 80 mm inboard cuts the worst modeled demand from 61.75 to 37.47 N. Only 25.72 mm of further inward radius loss remains before the narrow example again exceeds 40 N. The changed forks [collide with covers](S66/studies/s66/out/seat.csv) in both stow orientations. Their force benefit cannot be applied to the unchanged connected trace.

At the end of that trace the trailing roller needs at least 128.511 mm of freely yielding axial retreat under the modeled closer motion. Even with ideal immediate withdrawal at 100 mm/s, [the sampled additional travel](report/return71.txt) peaks at 66.93 mm. No passive release is demonstrated. The wider host study reported collisions in all 24 pressure-loss cases while crossing or exchanging, plus 12 clear cases after passage. No complete path through release and normal relatching exists. Do not wedge, bypass or obstruct egress. Record an unavailable route when necessary.

The earlier angled pull is a different test. With the chosen scrub allowance, both split-grip directions fail all 90 samples while uniform traction meets the two scalar limits. An isolated contact or visited pose cannot authorize a door cycle.

## Endurance and the price of alternatives

The [T51 estimate](report/totals71.txt) assumes 39 W of drive-side and 12 W of upper-side loads can move safely to an isolated auxiliary module. This adds 38.61 Wh of total three-hour consumption in return for shifting demand. The model still depends on safe isolation, fault response, coordinated source limits, charging restrictions, actual wiring and thermal performance. Each rail must independently retain reserve. No credit for transferring surplus charge between rails.

| T51 case | Drive margin Wh | Upper margin Wh | Auxiliary margin Wh |
|---|---:|---:|---:|
| Three hours, mild | +15.07 | +49.92 | +21.77 |
| Three hours, cold | −141.84 | −106.98 | −33.53 |
| Four hours, mild | −202.19 | −151.82 | −49.31 |
| Full survey, mild | −1,081.90 | −1,260.83 | −321.05 |

Margins include 5% growth. The grouped 24-room example consumes 4,030.91 Wh before growth. Four precharged sets and **three staffed exchanges** yield a proportional 7/6/6/5-room example of 610.38 minutes, rising to 730.38 if every extra half-hour occurs. Under that extra contingency 10 of 161 room partitions fit T51, none if both floor boundaries must be exchange points. The separate T51all sensitivity using the earlier L47 and S65 loads fits zero of 161. These are scheduling bounds. They do not demonstrate a safe exchange location, a reachable charger, autonomy or uninterrupted coverage.

The B44 drive deficit is 75.52 Wh before growth and 112.63 Wh with 5% growth. The G70 source description labels the latter raw. Replacing just the four 20 W release loads by 17 W gives a deficit of 86.44 Wh, or 48.33 Wh under conditional parked isolation. The [same coil substitution on T51](report/scope71.txt) would instead leave 41.26 Wh, only 5.31 W per wheel during 111 rolling minutes before growth. **It does not include a measured replacement motor load.** The [electrical stress screen](report/rails71.txt) also finds that the modeled 20 Nm demand per wheel at 60 mm/s exceeds the cold 30-second cap. Independent drive-side energy absorption, source disconnect, braking and loaded thermal tests remain open.

| Alternative, separate partial scope | USD | Other currency | Key exclusions |
|---|---:|---:|---|
| B44 comparison | 13,685–20,475 | CNY 9,116 | 85 open lines |
| B44 with T51 | 15,138–22,643 | CNY 9,116 | 92 open lines, service fixture and spare sets excluded |
| G70 trial replacing B44 corners | 16,290–25,355 | EUR 319.96 | 21 open module lines including four brakes, plus inherited gaps |

[Cost rows](EE71/hardware/electrical/ee71/tables/corner_cost.csv) are incomplete estimates. T51 includes USD 8,528.88 in purchase references and USD 5,625–11,970 for professional work. Its incremental purchase references total USD 842.57. G70 includes one USD 89 placeholder and removes the old corner cost and CNY amount. Four stations alone use USD 2,070.27 and EUR 319.96 in stock plus 18–37 estimated shop hours. Normalizing the high rate from USD 135 to 90 per hour lowers the G70 high project comparison to USD 23,690.19. No landed saving is established.

G70 weighs 141.555 kg in the growth model, down 17.68–18.70 kg against [R70](https://github.com/tysonalcorn/SPARK-1/tree/e0fb38135e70fc14f50df71bd42a67e3409cfcd3/studies/r70) drives but **up 4.410 kg against B44**. The EE71 stack comparison with G70 and the changed clamp reaches 147.051 kg. The separate S66 lever set adds 3.430 kg before outgoing hand credit, USD 1,008–2,511 shop allowance and USD 46.56 bearing references, with 13 open groups. These branches have no common integrated cost or mass release.

## Head and service

L48 models 8.617 kg, down 406 g against the older moving comparison and up 427 g against the parked head. Its [partial USD 683.84 references](report/head71.txt) exclude 60 unresolved entries. The USD 3,309–8,088 scenarios already include those references and shop allowances. Do not add this as a second head to any vehicle estimate.

The changed parked groups have at least 6.646 mm of separation along Z in the rounded envelopes. The 26,196 pair count covers only these groups. [The through-shaft check](report/tube71.txt) shows a different issue. Just 0.20° of relative key clocking produces overlap. At 0.21 mm radial displacement the brake hub contacts the housing while the backup still clears. [The rim roller](report/rim71.txt) has no nominal squeeze. No transmitted torque is guaranteed.

Sequencing lowers the nominal stationary pickup comparison from 32.91 W to 23.32 W. Overlapping recharge with hold reaches 27.73 W. The larger impact permits a modeled 27.63 ms brake term after 34.66 ms of prior delay. The 27 ms reference is an average. Measured worst-case response, independent retention, fault isolation, cable termination and recovery must precede any motion.

[Reproduction guide](GEOMETRY.md) · [Archive digests](sources.csv) · [File selection](scope.csv) · [Prior reviewed results](https://github.com/tysonalcorn/SPARK-1/tree/e0fb38135e70fc14f50df71bd42a67e3409cfcd3/studies/r70)

