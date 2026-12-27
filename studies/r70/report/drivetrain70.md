# Four powered contacts within the 629.7 mm envelope

**Reject the two G69 substitutions. Keep the shaft support, wheel retention and independent stopping requirements.** The comparison uses an ideal rigid wheel and imposes geometric loads before estimating service life. It does not qualify a wheel, stop, electrical rail or route.

## Manufacturer correction

The [Oriental Motor BLV R brochure, PDF page 18](https://www.orientalmotor.com/products/pdfs/2018-2019/569%20BLV-R%20Brochure.pdf#page=18) lists the 100 W parallel head in separate ratio columns. The [GFV5G100 package](https://catalog.orientalmotor.com/item/blv-r-series-brushless-dc-motor-speed-control/100w-blv-r-series-brushless-dc-motors/blmr5100k-gfv-b-gfv5g100-blvd-krd) is 100:1. Read the last column. The frozen [motor table](../G69/studies/g69/results/motor.csv) uses the neighboring **50:1** column. Keep those rows as historical inputs and use the corrected values below.

| Motor speed | G69 gear output | Correct 100:1 | Wheel after 2:1 chain at assumed 90% | Wheel cap from shaft overhang |
|---|---:|---:|---:|---:|
| 1 to 3,000 rpm | 13.7 Nm | 27.4 Nm | 49.32 Nm | 20.50 Nm |
| 4,000 rpm | 10.3 Nm | 20.6 Nm | 37.08 Nm | 18.45 Nm |

The 30-tooth chain pitch radius is 45.562 mm. Taking the 10 mm overhung rating of 500 N at low speed and 450 N at the upper endpoint, the cap is pull times pitch radius times assumed efficiency. Slack tension, offset errors and transients reduce this already ideal bound. At 60 mm/s, a 30.12 Nm challenge needs about 735 N before slack. A supported sprocket would require a new bearing, spindle and interference review. The [GFS5G200FR](https://catalog.orientalmotor.com/item/blv-r-series-brushless-dc-motor-speed-control/100w-blv-r-series-brushless-dc-motors/blmr5100k-gfv-b-gfs5g200fr-blvd-krd) comparison uses 200:1, 54 and 40.6 Nm per brochure p20. At a 40 mm cantilever the high-speed load comparison is only 933 N. The two layouts report 42 and 40 fixed contacts respectively. The latter adds eight internal contacts. The rebuilt right-front brake reservation alone enters the rail by 572.803 mm³.

The [BLVD-KRD instructions, pp16 and 35](https://www.orientalmotor.com/products/pdfs/opmanuals/HP-5140-8E.pdf#page=16) distinguish 2.6 A rated input at 48 V from a supply with at least 5 A capacity per 100 W unit at 48 V. Four independent full allocations give **20 A or 960 W** before brakes and control. This is a supply sizing comparison. Actual simultaneous current and the feasibility of sharing a protected bus are unknown. The 55 V allowable ceiling leaves just 0.4 V above a nominal full 54.6 V pack. Verify charge tolerance, branch losses, interruption and regenerative absorption before any electrical integration.

The [Miki BXR-08-10-012](https://www.mikipulley.co.jp/en/electromagnetic-clutches-brakes/offbrakes/holding/bxr) 12 Nm is static. Its holding and emergency role is different from the powered [111-10-12G](https://www.mikipulley.co.jp/jp/electromagnetic-clutches-brakes/onbrakes/flange/111) 20 Nm dynamic rating. A power failure cannot assume powered braking survives. Prove independent feed or energy reserve, end-to-end delay, hot friction, fit, brake sequencing and load-side mechanical capture. Four released BXR coils at 19.4 W for 111 minutes consume 143.56 Wh before conversion. The inherited model rises by 179.18 Wh and misses mild three-hour propulsion by 23.84 Wh after 5% growth. Its interpolated threshold is 16.94 W per coil. The 0.002 W difference between the direct interpolation and the carried estimate is immaterial.

## Independent travel and arrest check

[Half-plane replay](lip70.py) eliminates one horizontal reaction per side analytically. It projects each contact's normal, friction, direction and torque inequalities onto two variables, left-side pitch contribution and total horizontal force. It clips their feasible polygon against both sides, with equilibrium fixing right-side pitch. A contact with failed torque can still carry vertical load. Grade cases are −2%, level and +2%, both travel directions and both signs of level change. The correction to gravity center is +24 mm longitudinal and −24 mm lateral on a 144.748 kg comparator. The independent runs at the four higher mass allowances hold this center fixed. They cannot predict a redesigned center or suspension.

All **120 grouped counts** match. Require powered travel before a fault and the ability to arrest and hold at each modeled position with zero or one torque path lost. Never require continuing a damaged route. The optimistic caps are 23 Nm travel, 20 Nm powered stop and 12 Nm hold. For braking, drag uses only retardation, while balance allows surviving wheels to push. There is no authorization to rely on that control policy. 

* At the 10 × 1 mm joint, square approach, each uniform surface passes 12/12 combinations. Each split surface passes only 2/12. Those counts persist at the four higher mass estimates.
* At a 31.75 mm gap with 6.35 mm offset and uniform 0.8 grip, a +8° approach cuts the intact travel peak from 22.01 to 16.17 Nm. Its one-out hold peak is still 22.38 Nm against 12. No combined capped configuration passes this offset or 12.70 mm, even with favorable redistribution. The larger pair is a hypothetical stress case based on separate [Access Board gap and leveling provisions](https://www.access-board.gov/ada/chapter/ch04/#40743-platform-to-hoistway-clearance). Measure actual signed offsets and clearances at each landing in each direction.
* Slowing from 60 to 20 mm/s reduces a kinematic 100 ms delay plus 0.02 g deceleration estimate on a downhill approach from 23.14 to 6.98 mm. Traversing the axle spacing plus gap then takes 20.29 s. Actual wheel and brake compliance, side force, initial contact impulse and building timing remain open. The assumed brake housing and parallel motor sit 12.5 and 12 mm above a level floor. Verify their full swept paths against steps and deflection before considering a trial.

Keep any unavailable route explicitly recorded. No inference of autonomous floor changes, emergency use, blocked egress or a safe real stop follows from a feasible slice.


## Grip bracket

For the square 6.35 mm reference, solving without torque caps by bisection gives a common friction threshold near 0.6374 for intact travel, 0.7799 for one-out hold and 0.9462 for one-out **active balancing**. G69's evaluated high brackets are 0.6377, 0.7801 and 0.9464. The coarse and fine solutions differ by less than 0.0003. One-out **retarding torque only fails even at 1.5**. Quoting 0.946 as a passive brake property would hide the active redistribution assumption. Both models retain the wheel support after torque loss. Neither covers a seized wheel, tire separation or a lost bearing.
