# Which pieces can be economical?

**Keep the common metal upper interface, stock crossmembers and serviceable electrical modules as design directions. Retain a purpose-made wheel spindle and a positively restrained bearing seat in the cost allowance.** A lower catalog motor price does not buy the missing arrest, wheel retention or supported pack transfer.

## Scope and double counting

All amounts below are comparison inputs in USD unless marked. They exclude freight, tax, import and supplier qualification. See [EE62 line items](../EE62/hardware/electrical/ee62/tables/RS_BOM.csv), [S58 lots](../S58/studies/s58/out/lots.csv) and [independent arithmetic](cost63.txt).

| Scope | Priced inputs | Additional assumptions |
|---|---:|---|
| G60 stock subset | $1,983.85 | Frame $403.91, rack $84.90, four integrated drives $900 and four parking brakes $595.04. The $895.60 motor saving versus four $448.90 units is already realized. Static brakes receive no service arrest credit. |
| G60 with bearings | $2,077.77 | Adds $93.92 for eight 6005 references. Wheels, machined shaft stations, pins, crush tubes, supports and other tooling remain open. M17 includes gauges for M13–M16. A purchased station would displace the matching entries. |
| EE62 with stud contactors | $5,497.45 | Includes the preceding $2,077.77, two $649.99 pack bundles, $608.94 in regulators and $1,510.76 protection. 20 priced rows, 32 open. Excludes the optional extra pair and test equipment. |
| EE62 with board contactors instead | $5,031.09 | 20 priced, 33 open. The $466.36 reduction is more than offset by the $535 added board and tooling assumption in the planning case. |
| S58-R / D2 alternative | $2,956.02 and €579.66 | 16 USD and two EUR references, 13 open. Its own pair of packs, frame and drive stock overlap the above options. Do not add them. European listing for wheels leaves US landed cost open. |

At assumed $90/h, EE62 planning allowances are $9,052.50 for stud and $9,587.50 for board, giving $14,549.95 and $14,618.59 in their modeled scopes. For example, stud allowances include $1,440 spindle work excluding bearings, $1,020 suspension and independent capture and $1,160 stop and containment. These estimates do not resolve the individual open lines. Replace the allowance when a matching assembly is priced. There is no complete robot price here. Arm and head hardware, sensing, compute, finishes, workholding and qualification still require a reconciled boundary. The [neck study](yaw63.md) covers a separate partial purchase.

## What can actually be bought?

* Use purchased bearings, tube, bolts and pre-cut stock in repeated sizes, with a common layout gauge. Two 463 and two 336 mm D2 rail blanks with four 3 mm kerfs leave 218.8 mm from six feet before end cleanup. G60 uses a different section and lengths. Keep positive shear features, crush sleeves and machined datum faces in the load path.
* The [Timken UCP205](https://cad.timken.com/en/item/u-series---pillow-block-mounted-bearings--ucp-200-/ucp-pillow-block-units/ucp205) matches the 25 mm bore. Its 140 mm base exceeds the 78 mm available length by 62 mm. Two 38 mm housings exceed the 44 mm width by 32 mm. Even the two 34.1 mm inner rings would exceed it by 24.2 mm. One unit does not reproduce the opposing bearing reactions across 23 mm centers. A set screw alone cannot establish independent wheel capture.
* In [D2 shop scenarios](../S58/studies/s58/out/operation.csv), replacing all four bearing blocks with retained stock double-bearing cartridges would need to beat ($226.29 blank + $116.80 bearings + $288–720 labor) / 4, or **$157.77–265.77 per corner** including adapters and installation. A finished spindle has a separate $106.29–241.29 comparator. Require a dimensioned and rated overhung load path, independent axial retention, brake seat, correct keyway and removal path before any credit. No matching stock assembly has been established. Repeated machining from common blanks with purchased inserts remains the more defensible planning case. D2's whole $1,548–3,870 shop range counts those operations already.
* [Drive audit](drive63.md) compares the 24 V and integrated drives on equal line categories. The cheaper option requires a compatible bus, regen sink, stop and service restraints. Four axes require independent current control, fault isolation and measured deceleration. Power-off parking torque alone is insufficient.

## Mass and service

G60 custom starts at 123.015 kg. EE62 adds 0.321 kg for the K39 comparison and a net 4.611 kg for changes to rails, boards, protection and mounting after retirements. Stud planning gives 127.946 kg or 136.825 kg with the denser host. Board planning is 0.800 kg lighter subject to its integration assumptions. Neither value includes a demonstrated complete safety system. Do not assign K39's mass to P39. S58-R is separately 120.804 kg or 129.219 kg without its 8.415 kg retirement credit. Use the heavier cases for sensitivity until one positive replacement map exists.

1. **Upper receiver.** [All 392 signed reactions](table63.txt) agree with S58-R at the four ±92/±140 mm stations. With the arm extended and right front tie lost, the opposite tie must pull down by 308 N under gravity. Independently maximizing over heading gives 409.6 N for the 0.10 g screen, or 433.2 N for the separate 22.2 N at 1,100 mm door case. These are before pry and impact, with no upper tie force credited to the ground contacts. They require an actual through-metal backup and verified supporting structure.
2. **Regulator access.** [Same-coordinate transfer](rack63.txt) matches 33 retirements on S58-R. All 30 EE62 primary gauges clear seated. A seven-part group clears at +10 mm but gives eight intersections totaling 1,988 mm³ at +30 mm against J24 and T9 hardware. All eight tool approaches clear early and give 16 hits after closure. The earlier dual layout gives five pack overlaps totaling 13,877 mm³. Require an independently supported staged path, protected contacts and a disconnect sequence before assuming service. This overlay does not establish electrical compatibility with D2.
3. **Lower service and panels.** [Cartridge evidence](cartridge63.txt) requires separate supported chassis and cartridge retention. Include the 8.547 kg bottom assembly with sleeves when sizing a transfer fixture. [Independent mesh checks](mesh63.txt) found one closed, consistently oriented triangle component and no collapsed-index triangles per panel across 26 samples. Generic PrusaSlicer 256 mm screens with 0.4 mm nozzle, 5 mm brim and supports sum to 1,992.45 g and 144 h 19 min 41 s. Minimum reported edge allowance after 0.35 mm is 15.46 mm and maximum height 164 mm. Verify the actual Flashforge Creator 5 Pro printer profile, toolhead movement, supports, brim and any purge hardware, then validate seam and shoulder coupons before a full print decision. No physical fit or structural credit.

## Energy and coverage

[EE62 replay](bus63.txt) covers 72 profiles, 360 capacity cases and 1,920 source-branch checks. A modeled 1,440 Wh source on each rail at 80% health, 85% temperature factor and 80% dispatch gives **783.36 Wh per rail**. Spare energy on one cannot rescue the other.

| 130 kg comparison | Utility Wh | Traction Wh |
|---|---:|---:|
| Mixed 3 h | 722.46 | 743.70 |
| Adverse 3 h | 739.87 | 878.23 |
| Mixed 4 h | 960.97 | 991.60 |
| 24-room uninterrupted example | 2,183.46 | 1,986.87 |

The [single pack report](power63.md) terminates at a different voltage. Using its 1,355.4 Wh only as a sensitivity gives 737.34 Wh dispatch, **6.36 Wh short** of the modeled three-hour traction load. Measure usable energy through the actual cutoff under temperature, aging, imbalance and load. The nominal 24-room profile encounters reserve about 133 minutes into a 469-minute task. EE61 estimates only the earlier upper load. Do not add it to EE62.

Only 148/960 paired stress cases pass the voltage and rail screens. For a 44 V source, 0.20 Ω series resistance, 242 W arm and four 20 N·m drive comparison points, the size 90 pickup comparison gives 40.550 V utility and 41.869 V traction. Substituting the size 100 pickup at 82% conversion adds 16.93 W upstream and gives 40.458 V below the 40.5 V guard. No brake selection, startup or thermal margin is established.

[216 assisted schedules](trip63.txt) reproduce the reported arithmetic. At 65% net of 240 W per charging channel and 1.05× leg energy, the conditional metered 8/7/6/3-room plan takes 897 minutes with two alternating pairs and one delay, or 927 with a delay each leg. Four ready pairs give 658 or 748 minutes. The stock 7/5/5/5/2 plan takes 1,094 or 1,124 minutes with two pairs. Each additional pair adds $1,299.98 before carriers, restraint and handling. These are planning calendars with attended cold exchange and independent chargers. Neither uninterrupted coverage nor safe unattended return, charge and resume is established.
