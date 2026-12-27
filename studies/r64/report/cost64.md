# One powered corner before four

**Recommendation for design work.** Use a common removable four-station chassis. Compare the integrated wheel first for shop effort, retain the 48 V direct drive as the electrical comparator and retain G61 as a costed machining baseline. There is no demonstrated complete low-cost wheel station. A low-priced motor does not establish a cheaper drive once conversion, fit and brake hardware are counted. No order list or installation is released.

## What the stock prices cover

Frozen U.S. dollar references from [G61](../G61/studies/g61/results/corner_cost.csv) and [S59](../S59/studies/s59/out/one_corner.csv). European wheel prices remain in euros. No currency conversion, tax, freight, cutting charge, customer discount or manufacturer quotation is assumed. See [geometry and quantities](corner64.txt), [scope comparison](match64.txt) and [assumptions](residual64.csv).

| G61 powered station | Quantity | USD for first with whole stock | USD allocated per corner if four |
|---|---:|---:|---:|
| HG100 motor and BLD-515C | 1 each | 121.57 | 121.57 |
| SKF 6205-2RSH | 2 | 29.20 | 29.20 |
| 6061 carrier blank | 1 cut | 226.29 | 56.5725 |
| 4140 stub blank | 1 cut | 65.17 | 16.2925 |
| 8 × 7 × 45 wheel key and M6×65 ties | 1 and 4 | 2.89 | 2.89 |
| Phase and Hall pairs, four restraints | 1 + 1 + 4 | 3.47 | 3.47 |
| **Priced core** | | **448.59** | **229.995** |
| [Blickle 459719](https://www.blickle.us/en-us/product/gthn-150-25h7-459719) wheel and hub | 1 | €143.99 | €143.99 |

* Four cores consume one 18-inch aluminum and one 24-inch steel length for **$919.98 plus €575.96**. Multiplying four stand-alone lots would buy three extra lengths of each and overstate stock by $874.38. Four 78 mm housing cuts and four 101 mm stub cuts are length allocations. [Aluminum](https://speedymetals.com/ps-2354-28-2-12-x-3-12-6061-t6511-aluminum-extruded.aspx) and [steel](https://speedymetals.com/p-62-42gr1375.aspx) alternatives at the review snapshot put a one-off core with two 12-inch lengths at $376.58 plus its wheel. For four, using 18-inch steel at $55.86 saves only $9.31. The nominal 18-inch minus 0.50-inch short tolerance gives 444.5 mm against 432 mm if each stub requires 3 mm kerf and 4 mm facing. Check actual workholding, final dimensions and end loss before credit.
* G61's $700.27–1,190.77 per allocated corner uses 3.55–9 h × $90, $2.019 hardware analogs and a $148.76 unfit brake placeholder. First article on the reference whole bars would be $918.87–1,409.37 plus the wheel at that same incomplete scope. No credit for emergency stopping or secondary capture. $1.16 spare key excluded.
* S59's $20.21 allocated stock consists of one 106 mm angle share plus four flange screws, four rail screws and four nuts. The full 36-inch length ($141.58) covers four such cuts, four 110 mm rejected catch plates and 24 mm proposed kerf. The [integrated assembly listing](https://kincorobotics.com/product/iwmc-series-dc-robot-motor-and-wheel-hub-for-agvs-amrs-industrial-robots-400w12nm300rpm400kg-est-payload/) adds **$401–427 as a family proxy only**. One controller, motor, gearhead, tread, hub bearings, encoder and motor brake are inside this price comparison once. Adding $95–240 assumed local work gives $516.21–687.21 allocated, $640.42–811.42 first on full stock or $2,064.84–2,748.84 for four. The rejected passive supports increase that last scope to $2,640.06–3,684.06, before 12 open corner and shared groups. No interchange with G61 rail stock or electronic prices.
* S59's [whole-project illustration](../S59/studies/s59/out/cost.csv) of $7,515.93–9,909.93 plus €3.70 incorporates conditional bus, shop, four spools and proxy amounts. It includes those rejected supports. It cannot be added to either scenario below or treated as the price of a complete robot.

## Price the missing work visibly

The following design sensitivities substitute explicitly hypothetical costs for local unknowns. They price a target scope before sizing is closed. No complete landed figure is available. Low, planning and high are assumptions, independent of supplier availability and separate from catalog references.

| Local USD illustration | First low | First planning | First high | Four low | Four planning | Four high |
|---|---:|---:|---:|---:|---:|---:|
| G61 custom, add €143.99 per wheel | 1,125.11 | 1,916.36 | 3,407.61 | 3,386.06 | 6,071.06 | 10,956.06 |
| S59 integrated family, wheel included | 1,170.21 | 1,899.96 | 3,297.71 | 3,997.23 | 6,436.23 | 10,947.23 |

* G61 retains its priced core and $2.019 fastener proxies. The unresolved service brake, shaft retention, load sharing, hubs, spacers, sleeves, loom and thermal hardware receive $346 / $661 / $1,277 per corner in place of the parking placeholder. Shop labor uses 3.55 / 6.275 / 9 h at $70 / $90 / $120. The fixture and inspection allowance of $80 / $240 / $600 applies once per project.
* For the S59 modification, the same BR, RP, SR, EL and IS rows carry the wheel brake, backup, sleeves, electrical peripherals and load-sharing allowances. No extra spindle, internal bearing seats or rejected passive pair. Add $55 / $110 / $220 per station for two matched locating pins, anti-rotation hardware, washers and locking detail. Combined additional materials total $378 / $716 / $1,387. Include the flange fasteners and nut reference ($0.84), consumables ($5 / $10 / $15), shop 1 / 1.75 / 2.5 h plus 1.25 / 2.375 / 3.5 h for secondary retention, brake mount and inspection at the same rates. Full bar and one $6.29 minimum lot replace fractional stock and the four M6×65 screws per corner. A shared fixture is counted once. This is a design allowance for an untested interface. The alternative bolt is neither an equivalent grade nor an approved substitution.
* At these midpoints S59 costs $365.17 more in USD for four before the G61 euro wheels and different buses. The modeled break-even price of $322.71 per integrated unit excludes both of those terms. Include the cost in USD of **one** euro wheel, plus **one fourth** of the difference between validated HG and integrated shared power hardware, to obtain the actual comparison threshold. Neither amount is settled. The four G61 corners plus the split converter, sinks and output clamps alone are $6,754.84 plus €575.96. Each extra paid shop hour per corner adds $360 at the midpoint. An omitted $100 per-corner brake interface changes the comparison by $400.
* Independent local safety has no validated priced device. If it requires a new spindle or bracket, rebuild those estimates. A 4 N·m [SWB-05](https://www.omc-stepperonline.com/dc-electromagnetic-brake-24v-4-0nm-566oz-in-for-nema-34-stepper-motor-swb-05) is only a static comparator, with a 12 mm bore against 14 and 25 mm candidate interfaces. Exclude cheap brake-only substitutions. Power distribution, arm, neck, reusable tools, enclosure, rework, inspection trials, shipping, duties and safety qualification still require separate scope.

## Keep the records disjoint

G61's active stock references total **$3,280.73 plus €579.66**. The $25.44 of incremental corner references assumes the corrected keys, screws and connector set. It is not an adjustment to the separate EE63 study. Out of 20 sleeve and 26 washer occurrences, four sleeves and ten washers remain elsewhere. All 16 main ties belong to wheel groups. No credit for changing all installed keys before updating the native model.

EE63 [matched subsets](../EE63/hardware/electrical/ee63/tables/cost.csv) compare four direct RS03 at $4,413.60 and HG100 with two 24 V branches at $4,617.54. Saving $413.72 on motor/controller lines is offset by $22.88 more bearings, $505.78 converters and sinks, and an additional $89 clamp. The difference is **+$203.94**. The single-branch case saves $137.95 but leaves only 9.84 W below 600 W at the sampled trace and fails the 998.4 W challenge. The old motor replacement saving cannot recur.

The EE63 [inset register](../EE63/hardware/electrical/ee63/tables/inset_BOM.csv) totals **$5,697.94 plus €579.66** with 54 open parent entries. The older $5,897.32 bridge uses the inherited $297.27 TEP5 instead of a $97.89 RSD5 reference. Do not add both. The inset starts with the same G61 bill, two protected source bundles and one set of controllers, bearings and motors. It cannot be added to the matched subsets or the wheel scenarios. Keep the [stationary head stock](yaw64.md) as its own overlapping comparison. No parked BOM change follows.

