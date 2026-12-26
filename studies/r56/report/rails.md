# R56 · Which EE53 limit comes first?

**Keep motion and survey operation on hold.** The assumed full burst can fail before the 15.60 Ah reserve. Applying EE53’s own end-of-duty stress check at every timestamp in its cold uninterrupted survey first falls below 40 V at **120.62 min**, ahead of reserve at **137.98 min**. This is an additional dispatch sensitivity at 1.25 times withdrawn Ah, not a prediction of a live voltage trip. The 469.38-minute grouped trace cannot establish a return route or a number of completed rooms.

* Cold mixed3 first misses at 178.27 min. At 180 min upper and drive use 13.325/13.207 Ah and yield 39.932/40.232 V on the reserved burst. Independent arm capture could raise upper to 41.125 V if proved. The 155 W L30 pickup allowance remains hypothetical. The [ARTUS specification](https://artuscn.com/wp-content/uploads/2026/10/ARTUS-AHM-Mid-Size-Harmonic-Actuator-Specification.pdf#page=11) gives no demonstrated pickup limit here.
* The different mixed4 sequence misses at 168.23 min cold and reaches reserve at 190.29 min. Even with three attended field blocks and a separate export, just two of four cold screens pass. Largest upper withdrawal leaves 0.0314 Ah before reserve. No safe exchange or autonomous completion follows.

## Avoid combining unrelated load maxima

The G52 contact layout with EE53’s parked mass places the 509.19 W front estimate at a deliberately conservative bound. It combines the worst single wheel with all weight on the front pair. At wired three-hour cold depth with 1.125 V delivery allowance this bound gives **39.987 V**, versus 40.115 V at the earlier regulator-only boundary. With simultaneous front reactions from each support triangle, the maximum falls to **397.63 W / 40.227 V**. Both reach **20.625 Arms** against the [20.4 Arms comparison](https://b-drives.com/wp-content/uploads/eWheel_family_2025.pdf#page=9). Verify hot torque and current under actual individual reactions before sizing converters.

At a 6.35 mm lip and 31.75 mm gap, none of 144 cases meet factored grip at 0.60. Concentrated rear demand requires 833 W after delivery allowance, beyond the [CFB card](https://www.cincon.com/productdownload/Datasheet-CFB600-series.pdf). The 26.92 A / 39.30 V overload extrapolation is a rejection only. Mixed3 contains no compound sill.

Run `python3 rails.py` from this directory. The script needs EE53 tables `mass`, `path`, `profiles`, `prefix` and `peak` in CSV format. It embeds only the audited numeric phase triples for four traces and verifies them against the complete hashed stages table when present. Independent integration uses ≤2 s steps. Motion power assumes 65% gearing efficiency, 0.24 Ω phase resistance and 90% inverter efficiency. No physical validation.
