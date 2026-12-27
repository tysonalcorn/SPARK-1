# R68 electrical cross-check

**The 141.000 kg CR/L44 scenario needs lower drive demand or a different protected supply.** Moving more control load to the upper pack alone cannot cover 5% growth. The 21 W transfer and monitored arm stow are conditional. No operation, charging or assembly is qualified.

Run `python energy68.py TABLES` with EE67’s `loads.csv`, `energy.csv`, `impedance.csv` and `kinco.csv` together. This independent replay integrates stage watts and seconds on separate rails. The assumed pack cutoff, health, temperature and reserve factors leave 666.84 Wh each in mild conditions or 509.93 Wh cold.

|Scenario|Upper / traction Wh|Mild reserve or end, min|Cold, min|
|---|---:|---:|---:|
|3 h mixed|630.40 / 661.75|180 end|127.74|
|4 h mixed|836.81 / 882.34|167.79|121.50|
|24 rooms, 469.38 min|1947.63 / 1778.80|124.83|98.83|

The grouped phases determine reserve timing. They cannot locate the robot on a real route or guarantee return. Mixed use omits the two survey sill phases.

* Traction has 5.08 Wh spare at three hours, a 1.69 W average allowance. At +5% it misses by 28.00 Wh. With the assumed 84% upper and 89% traction efficiencies, traction needs at least 28.91 W reassigned but upper allows only 22.31 W. Even ideal continuous choice of a fixed split peaks at 3.14% growth. The incumbent G9EA scenario has no feasible split even without growth.
* UK integrated wheels miss by 77.28 Wh even at 24 W total control logic. Holding everything else constant, only 1.07 W total would fit. Measure drive and idle power separately before crediting a lighter station.
* At 0 °C and 20% charge the 30 s screen gives 445.44 W against 454.57 W restart and 787.30 W sill. The assumed 19 A and 41.5 V limits require pack resistance at most 136.56 mΩ for that sill, 30.57 mΩ with growth, versus 268.40 mΩ modeled. Require measured pulse duration, aging, protection and controlled stopping evidence.
* The survey interroom average already includes 12 W for wakes. Adding 120 W to that average counts the mean twice. Removing it changes the 180 s comparison from 0.02 to 12.02 W spare. Neither comparison establishes six-second wake performance.
