<!-- SPDX-License-Identifier: MIT -->
# EE69 independent pack limits

Run `python3 packs69.py TABLES` with EE69 `dispatch.csv`, `continuity.csv`, `doors.csv`, `ideal.csv` and `line.csv`. The B30 budget model keeps propulsion and upper loads on separate supplies.

**Upper demand limits the survey.** Three mild pairs leave 52.88 Wh on the upper supply before exchanges. At 362.11 W the 36th additional 15-second door wait consumes the remaining margin. With 48 extra waits the deficit reaches 19.54 Wh. The model already budgets door time. These delays are additional and establish no physical clearance.

Even without extra waits, two staffed stops leave propulsion with 510.45 Wh spare and the upper supply 34.38 Wh short. Counting 33 minutes per stop and charging each rail its own stop energy gives minimum precharged pairs of three warm, four mild and five cold. The mild floor is 568.38 minutes before checking actual leg boundaries. Separately, recharging one initially full upper pack for the route requires at least 281.49 charging minutes at an ideal 54.6 V and 5 A. Neither approach demonstrates autonomy.

Three mild mixed hours leave 4.92 Wh at 5% extra demand. Three stress hours fall short 92.45 Wh on propulsion and four warm hours 52.30 Wh on the upper supply. If the upper peak persisted for 180 seconds at 0 °C, the paired-contact model predicts 40.888 V below the 41.5 V guard. Verify sustained duty and cold sag before sizing. No operating release.
