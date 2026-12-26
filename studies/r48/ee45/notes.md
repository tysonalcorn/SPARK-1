# R48 · EE45 power decision

**Energy and electrical qualification remain blocked.** Run `python3 -B ee45/check.py` from the review root. The replay verifies exact EE45, EE44, G44 and L22 ZIP hashes, reuses the 25-phase timetable, and independently calculates 56 joint-peak combinations, the panel target-path missions and 16 panel peak cases. All 288 numerical comparisons agree within 0.00001. They test this model only.

## Design decision

Do not size around a stationary brake alone. The 469.379-minute, 24-room model budgets 1,152 Wh from 1,920 Wh at 75% usability with 20% of that held back. The separate OEM traction reserve cannot be credited to the upper supply.

| Single payload source, 5,892 s moving yaw | Margin Wh |
|---|---:|
| Warm, current L22 balance under grade challenge | −63.92 |
| Warm, 3.8 kg at 70.711 mm eccentricity | −112.62 |
| Stressed, adverse balance | −727.08 |
| Warm, no stationary torque but unchanged moving yaw | −54.44 |
| Warm, hypothetical zero yaw motor input throughout | +22.19 |

At 5 rpm with unchanged moving time and the L22 grade hold, the warm case breaks even at **0.6624 N·m** constant moving torque versus 1.65 assumed. This is a required reduction, with no demonstrated mechanical authority. With adverse balance, even eliminating all moving yaw demand leaves −35.98 Wh. Conversely if the axes need 18 W in intervals where warm assumes zero axis demand, the L22 grade case drops to −154.90 Wh. Establish actual moving friction, acceleration, copper loss, passive capture and drive-off time. The separate 480 Wh alternative leaves only 19.44 Wh on its body supply warm, and fails both reserves stressed.

## Independent protection and current

- Scheduled warm grade minimum is 40.811 V. The separate stressed 240 W arm challenge demands 625.67 W. At 42 V open circuit, 0.20 V fixed loss and 0.15 Ω it delivers 39.419 V against the 40 V system screen. At this load the path needs at most 0.11508 Ω. Otherwise the 40 V floor constrains arm draw to **120.55 W** alongside the simultaneous maxima, before additional margin. Treat the floor as a design assumption. A larger converter alone cannot solve source sag.
- The [80 mm joint](https://www.leadshine.com/robot-detail/HJ2-80F101D24-BK-EC.html) lists 5 A rated. G44 factored 22.2 N pull plus 5 N down gives 5.144 A planning and 5.728 A adverse under the assumed 52% transmission efficiency. The modeled aggregate with grip is 114.23 or 130.27 W. These combine separate joint maxima. Motor current is distinct from DC source current. The [52 mm wrist](https://www.leadshine.com/robot-detail/HJ2-52H101D24-BK-EC.html) headline and detailed table conflict on rated torque. Preserve the 5 N·m comparison pending confirmation.
- EE45 uses an approximate [48 V converter curve](https://www.meanwell.eu/Upload/PDF/RSD-500/RSD-500C-48-rpt.pdf#page=4) for warm calculations. Efficiency across actual voltage and temperature, safe input startup, fault isolation, brownout capture, motor thermal duty and independent retention need evidence. No operating or charging authority follows.
