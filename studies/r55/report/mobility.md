# G51 independent mobility review

**Keep the 629.7 mm shell and hold the mobile base.** Swiveling casters materially reduce pivot resistance, but actual load sharing, structural retention and a balanced stop through one fault remain unresolved. This is an offline comparison. No assembly, lifting, purchase or operating approval.

Run `python3 -B mobility.py R54_ROOT` in this report directory with the six referenced G51 tables. The [recorded results](mobility.txt) use millimetres, kg, N and N·m. Counts describe specific sensitivities and are not reliability estimates.

## Common mass and geometry

The loaded keyed comparison is 103.558 kg at (22.19, −24.09, 380.10) mm. It **retains L28 and EE51**. It does not establish L29 or newer electrical integration. Deducting two 5 kg drive allowances and 0.759 kg of inherited mounts, and adding 4.320 kg of swivels with carriers, saves 6.439 kg against four drives. Against G50 fixed wheels alone the pair adds 0.518 kg. The drive mass and support loads need measurement.

The [G-DOK catalog](https://www.gdok.co.kr/en/catalog/04_agv_caster_catalog_en.pdf#page=4) supports the 75 mm wheel and 30 mm offset comparison. The [TENTE sheet](https://www.tente.com/media/b3/4c/80/1773880376/ARB015922_FOOT_MASTER_GAPC_075_ASF_HUD_en_GB.pdf?ts=1773880376#page=1) is the separate 1.546 kg proxy. Resolve the 101 vs 102 mm height and verify plate, bearing and floor conditions. Across 1,296 indexed support cases the highest static rear load is 53.395 kg equivalent. The imposed 2× comparison exceeds 100 kg in 123 cases. A front reaction can vanish at one distribution endpoint in 192 cases.

## Where the four caster angles miss a fault

With the arm-side front contact lost, the limiting line runs from the surviving front (176, 236) to the arm-side rear contact. The worst line for the illustrated challenge is tangent to the 30 mm trail circle around (−202, −197.5). At fixed ledger CG the rear wheel angle is 315.923°. The nominal deficit grows from 66.25 to **70.43 mm** relative to both rear wheels facing forward. The 500 g reach challenge with +24 mm X and −24 mm Y grows from 111.27 to **115.31 mm**, or 117.10 N·m overturning. Include oblique orientations in the fault envelope. This sensitivity holds the other caster forward and neglects shifts of the caster assembly's own first moment.

As an energy scale, rigid pivoting about the two remaining edge contacts until an ideal point roller at (25.2, −224.2) closes a 2 mm gap takes 0.541° in that oblique case. Gravitational energy released is about 1.12 J. If only one catch absorbs that energy over 1 mm, this alone adds roughly **1.12 kN average** before continued gravity work. Roller width, contact migration, compliance, damping, fall speed and impact distribution are unknown. Static substitution at zero gap cannot establish catch capacity. Require a positively retained load path independent of the failed contact and a measured load-sharing envelope before opening this gate.

## Turning, passage and braking

At each of 54 stowed CG challenges in both directions, solve the two no-slip caster headings at slow steady pivot. Apply rolling drag of 0.055 times each rear normal, then balance longitudinal force and yaw at the front tires. The residual lateral capacities of their separate 0.60 friction circles must sum to at least the rear lateral demand. All 108 midpoint cases clear, but only **65/108** also clear both load endpoints. This optimistic steady screen excludes reversal, bearing stiction, shimmy and finite-speed inertia.

From all 2,389 occurrence rectangles the front-axis pivot envelope is 1,115.87 mm including 25 mm on each side. In an 812.8 mm opening the offset footprint leaves 34.70 mm smaller-side allowance at zero angle when the drive center itself is centered. Centering the outer envelope instead gives 66.55 mm. Over a continuous ±5° sweep the worst allowance is 5.91 mm with the drive center fixed at the opening center. Shifting it 29.89 mm toward +Y in the opening improves the model to 35.80 mm. Even the best constant shift over ±10° leaves only 4.66 mm. No allowance establishes door contact, moving passage or control accuracy.

- The trailing wheel push screen exceeds 0.60 in 2,127/2,592 indexed cases. The adverse coefficient reaches 1.691. The 38.585 N·m driven corner bound needs 18.31–22.54 Arms across the two assumed efficiencies, straddling the [20.4 Arms comparison](https://b-drives.com/wp-content/uploads/eWheel_family_2025.pdf#page=9). A 51 N·m nameplate cannot resolve crawl duty, backup interference, regeneration or pack power.
- With both sides, 6,535/7,776 longitudinal force and yaw balances are feasible under the assumed contact distribution. One side alone satisfies longitudinal force in 13,245/15,552 cases, but **zero** also balance yaw. The largest unresolved moment is 20.94 N·m. Demonstrate independently balanced arrest under power loss and partial contact before crediting the drive or the otherwise lower pivot effort.
