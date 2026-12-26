# R56 • Which chassis should carry the next load study?

**Keep the 629.7 × 630 × 1,219.2 mm exterior and investigate traction at the trailing support before refining battery location.** Neither chassis supports operation. First require a load-sharing model that can climb the agreed discontinuity, stay inside its support polygon during a single contact loss and stop without an uncontrolled turn. Carry both rail limits through the same fault and duty cycle. No drive, replacement pack or support mechanism is selected.

## The practical split

| Study | Result | Consequence |
|---|---|---|
| G52 center catches with front propulsion | 5,184 static single losses balance. Of 10,368 disturbed cases 88 fail. All 1,296 losses of a complete arm side fail. | Keep as the lighter comparison only. The [EE53 battery shift](DECISIONS.md) above the tower collides with both lids and still fails oblique loading. |
| S51 passive middle and rear supports | Frozen study reports 648 static and 629 disturbed passes out of 648 each, 9 of 648 raised rear approaches with sufficient grip and no balanced stops in 2,592 fixed-middle-brake challenges. | These populations differ from G52. Treat the reported fractions as design screens, not probabilities. The [independent bound](six.md) rules out solving both contact problems by tuning spring preload or ballast. |
| S51 supported assembly studies | 18 nominal metal seats. Thirty late tool paths obstructed in the frozen chassis sequence. | Rigid geometry gives no preload or capture rating. The first useful future article is the separate metrology fixture in [bench.md](bench.md), conditional on external support and independent containment. |

At the same EE53 reference loading, front-wheel-only propulsion needs nominal X at least 71.59 mm, even with an unloaded middle support. The right front loss at +0.10 g requires at most 28.39 mm. The 43.20 mm gap uses the same ±24 mm errors. Even perfect lateral centering at X71.59 with either front loss would require a CG height at most 17.85 mm under this screen. Front traction alone at X28.39 needs at least 0.905 friction versus the assumed 0.60. These are flat reaction bounds with 1.5 demand factor, 7% drag and the 6.35 mm lip plus 31.75 mm gap. Real reactions during pitch and impact need separate determination. Use the gap as a reason to **change how force reaches the floor**, not as a rating for a new wheel.

Check a powered trailing contact within the pods with independently retained shafts and distributed braking on both sides. The passive roller and brake references below give no powered or emergency rating. Require actual crawl torque and thermal limits, vertical wheel load through the edge, transition grip under asymmetric normal load, measured residual force and yaw if one brake or shaft fails, tolerance to route uncertainty, protected peak current, and containment through module removal. If the demanding transition cannot be met, mark it inaccessible pending a new design. A flat-floor study alone would leave the multi-floor goal unresolved.

## Mass and procurement boundary

[Ledger replay](ledger.txt) reconciles 48 base rows, 24 head rows and 48 electrical overlays including first moments. With 0.5 kg test load and two 5 kg motor allowances, preserve the original booked values below pending a signed retirement map. All figures are estimates in kilograms.

| Alternative | Booked | If the same earlier support is retired at the G52 placed value |
|---|---:|---:|
| S51 fixed, EE52 | 100.255576 | 99.863027 |
| S51 plus L30 and EE53 | 100.809352 | 100.416803 |
| G52 plus L30 and EE53 | 96.442117 | unchanged |

The [S51 bridge](../S51/studies/s51/out/bridge.csv) removes 16 legacy support charges totaling 2.929019976 kg. The [G52 ledger](../G52/studies/g52/results/removed_mass.csv) retires 36 placed IDs totaling 3.3215688 kg for the same earlier support function. That leaves 392.55 g extra in S51 against the placed basis. Keep this as a visible uncertainty separate from 366.37 g of explicit old-wall excess. The comparison difference falls from 4.367 to 3.975 kg only if the full placed retirement is appropriate. Before using the lower figure, confirm the inherited support charge against every old fastener and bracket and update all first moments, loads and stop cases. No weight saving has been secured.

The [36 procurement comparisons](../S51/studies/s51/out/lots.csv) include 28 mass-bearing groups matching 88 unique side components totaling 10.319373 kg. The four [hex](https://www.rotacaster.com.au/shop-product/127mm-omni-wheels/127mm-omni-wheel) and [bearing](https://www.rotacaster.com.au/shop-product/robotic-wheels/127mm-omni-wheel-bearings) wheel references total AUD 177.88 only. Their stated 360 g and nominal 110 kg manual-duty data cannot qualify traction, emergency loads or a driven hub. Do not add L30's separate USD 712.95 partial comparison to another electrical option. No complete priced alternative or procurement release.

## Brake energy and service

The [BXR-06-10-005 table](https://www.mikipulley.co.jp/en/electromagnetic-clutches-brakes/offbrakes/holding/bxr) gives 5 N·m static holding torque, 24 V, 17.6 W and 0.90 kg each. The 500 J work value and 0.05/0.02 s armature times for DC switching do not establish dynamic capture or vehicle stopping time. The 1.2° backlash alone corresponds to 1.33 mm at radius 63.5 mm. Equal full static transmission over-brakes and turns the chassis in [the modeled challenge](six.txt).

EE53 already allocates 74 Wh to primary release in the mixed three-hour profile. [Additional coil sensitivity](coils.txt) applies only if two 17.6 W middle brakes are extra. At assumed 85% conversion, the 1.85 h moving windows take the cold drive result from 13.207 to 15.047 Ah. Reserved burst falls to 38.787 V against 40 V. Continuous release takes 16.196 Ah against 15.60 Ah. This holds the original EE53 duty fixed and excludes extra rolling cost or power for trailing propulsion. A complete design needs a dated brake count, measured state duty, separate shutdown behavior, arrest timing, stuck/restart response and recomputed thermal budget.

[Independent reconstruction](systems.txt) matches the 2,421 S51 option IDs, bounds and volumes against the frozen overlay. The 89 additions are valid and 340 selected local comparisons clear. S51 preserves both bridges under separate names. The G52 host needs [one restored head bridge](DECISIONS.md), so its EE53 count is 2,411. Keep those distinct from the frozen 2,328-body S51 fixed STEP. Four straight underside tray drivers hit crossmember, rib or caps. Resolve all four on an independently supported detached carrier before closure or change the interface. Do not infer assembled reverse access.

[Seat replay](seat.txt) checks actual wall contact by a 0.01 mm virtual engagement. All 18 meet metal with no initial positive overlap. The smallest apparent guide patch is 49.48 mm². This gives no load capacity. Of 28 combinations of rotation and common X/Z translation, the 22 individual heel misses affect 19 poses and the 12 slot misses affect six. With the same errors applied to both, 19 of 28 fail at least one condition. A pure ±0.25° clock error or 0.15 mm along each axis can jam the pilots. Specify seated datums and common-mode tolerance before any fixture. Account for unilateral spring energy, guide binding and retention under a missing fastener before service.
