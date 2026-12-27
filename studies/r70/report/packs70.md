<!-- SPDX-License-Identifier: MIT -->
# EE70 independent endurance check

**N61 improves the three-hour model but leaves the survey limited by the upper pack.** Integrating phase power, mild mixed drive demand falls from 742.35 to 592.40 Wh. Upper demand stays at 630.40 Wh. Applying 5% growth against 666.84 Wh per independent supply leaves just 4.92 Wh, equivalent to 1.56 W additional average upper draw before growth. The adverse three-hour case misses by 391.80 Wh on propulsion. Even warm four-hour operation misses by 94.14 Wh on the upper supply.

The 24-room survey requires 1,540 Wh drive and 1,948 Wh upper before growth. One mild pair would need a 67.39% upper demand reduction even with propulsion solved. In EE70's proportional room model, the first and middle legs fit at most seven rooms and the final leg five with review and export. Four precharged pairs fit only 10 of 161 unrestricted splits. Requiring breaks after rooms 8 and 16 forces each floor into at least two legs. No five-leg split fits. Six pairs fit 245 of 1,330 such splits in 679.38 modeled minutes, including five staffed stops of 42 minutes each.

Run `python3 packs70.py TABLES` with `stages.csv`, `capacity.csv` and `partition.csv`. Actual floor access, elevator and door timing, protected exchange, voltage and thermal performance remain unverified. Staffed continuation gives no autonomy credit. Digital study only.
