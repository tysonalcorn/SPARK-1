# R64 independent L40 review

**Keep the paired bearing support for stationary comparison only.** The custom G61 scene has no compatible powered drive or brake. Continuous yaw remains a goal alongside independent expressive gaze. No handling, fabrication, procurement or motion release.

Run `python3 -B yaw64.py ../L40` and compare [the replay](yaw64.txt). Six local CSV files and one [inherited challenge row](https://github.com/tysonalcorn/SPARK-1/blob/ddbf71559f79126d387e5d9a2435506243d63e59/studies/r63/L39/paired39.csv) are pinned in [the script](yaw64.py) against L40 archive `f1bbda3f77c6ad619287c010f575a158cf19001f19c6348671d60aa0fd438988`. Loads and timing are independently calculated. Service and mass counts summarize the supplied records, without a new CAD run.

## Where the load goes

Resolving the [full moving-share challenge](https://github.com/tysonalcorn/SPARK-1/blob/ddbf71559f79126d387e5d9a2435506243d63e59/studies/r63/L39/paired39.csv) with seat 1 absent gives two distinct witnesses at 4.8×. At 338° with opposed 0.3 mm gap biases and 3 kN/mm stiffness, station 2 upper shear reaches 4.675 kN. At 7× it reaches 6.732 kN, beyond half the [DB100](https://www.spirol.com/assets/files/bush-alignment-dowel-and-bushing-catalog-us.pdf) 10.9 kN minimum shear. Half is a screening choice. At 11° with equal gaps and 15 kN/mm, station 3 lower shear reaches 8.152 kN. The [slotted post](../L40/post40.csv) needs 6.807 mm equivalent bearing length even at an assumed 120 MPa. Its average is 6.663 mm. One 1.5 mm wall takes 545 MPa in the first-contact sensitivity. A 0.01 mm positioning error leaves only 0.018° skew at the second bore with the first fixed.

Prioritize a supported crossmember with a positive shear seat and a genuinely independent arrest path. Check combined post and arm loading, sleeve engagement, recoil and actual damping. The 4.8× and 7× multipliers are hypotheses. A shared post or roof failure can defeat both restraints.

## Brake and power

The [Kendrion 33008169](https://www.kendrion.com/en/productfinder/group/product/brakes/33008169) trial uses 4 N·m and illustrative 21 ms onset plus 19 ms rise. With 3.189 N·m assistance it takes 26.72° from 5.4 rpm with a 17 ms jam pulse. Even the 0.5 rpm, 0.5 N·m case takes 14.20°. A sustained 1.961 N·m drive overcomes the brake. Manufacturer timing depends on test conditions, suppression, temperature and wear.

For the provisional 10° comparison, increasing the shaft twist allowance linearly with torque instead of freezing it at 4 N·m raises the modeled threshold from **6.66 to 6.81 N·m** with isolation and **10.13 to 10.69 N·m** if isolation fails. This static allowance omits elastic rebound, backlash beyond 0.4°, hub losses and separation. No safe speed follows. The separate rotary link trial still lacks positive attachment and its data lead hits the split clamp.

With the cold 36.02 Ω coil, 88% conversion and 8 W controls at 80%, staged pickup at 22.7 V draws 26.26 W. A 25 W ceiling would allow only **21.600–21.804 V** under the assumed pickup floor, before harness losses or ripple. No controlled pickup or fail-safe isolation is established.

## Service, mass and cost

[Tool records](../L40/service40.csv) give 30 clear early approaches and 30 blocked after closure. [Sweeps](../L40/sweep40.csv) change from zero to eight overlaps in 24 under the 0.72 mm stack. Review matched bores, cartridge and riser tooling before closing the roof and skin. Require separate captured support and verified removal paths before fastener release.

The [parked catch case](../L40/mass40.csv) grows 1.773 kg to 123.790 kg before powered completion. Pocketing saves 0.587 kg at reduced section strength. [Stock](../L40/BOM40.csv) totals USD 532.72 plus EUR 3.70 once, including USD 280.05 SKF lots. The inherited order field uses one priced lot for two bearings and for each five-piece locking lot. Keep these quantities explicit. Sixteen support rows remain unpriced. [Allowances](../L40/lots40.csv) add USD 415 and 31 hours at USD 90, yielding USD 3,737.72 plus the euro lot for the stationary scope only. No powered-stage total is supported.
