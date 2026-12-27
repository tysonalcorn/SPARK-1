# G61 independent review • support and braking

**The single rigid roller per side fails two competing requirements.** This replay uses the 122.017 kg `catch` mass in reach, four Ø150 mm drive tires and two Ø65 mm passive rollers. It excludes the heavier reserve cases, suspension hardware and any later chassis. The limits below are model results only.

## Standoff and support

After loss of the right-front or right-rear tire, rotate the rigid chassis about its surviving wheel diagonal until the right roller touches. Resolve three vertical reactions from weight and pitch/roll moments. A negative main-wheel reaction means that assumed set of supports cannot hold the body. G61’s diagonal stress case shifts the mass projection 24 mm in each adverse direction, then applies 0.07 g and a 22.2 N force at 1,016 mm toward the missing corner.

At 0.50 mm standoff, front loss needs roller X ≥35.511 mm and rear loss needs X ≤35.469 mm. The 0.042 mm mismatch survives continuous root solving between the 0.25 mm samples. The intervals meet at just **0.494 mm** with a wheel unloaded. This is a failure boundary, not a tolerance specification. At the modeled X +10 mm and 2 mm standoff, front loss gives −10.85 N even in the separate diagonal stop case without external force, and −120.78 N combined.

However, during a square crossing with the drive axles on opposite flats, the helper can already be over the higher flat. In the worse travel direction its distance from the high axle is at least half the 374 mm wheelbase. Pitch alone demands at least **3.169 mm** clearance for a 6.35 mm step and **6.329 mm** for 12.70 mm anywhere in the station search. At X +10 mm, the 31.75 mm gap sweep shows 1.531 and 5.040 mm intrusion at 2 mm standoff. The larger pair of dimensions is a hypothetical stress case. A passive spring accommodating that interference still has to preserve drive normal forces and arrest the body if a spring or guide fails.

## Loss of the physical right-front contact

A separate straight 2% downhill comparison uses nominal CG, 0.49033 m/s² deceleration, no steering or scrub credit and a 1.5 force reserve. The diagonal pivot leaves the opposite corner elevated. A passive catch carries weight but cannot deliver commanded wheel braking. With no external force, the sole right drive has 179.72 N normal force. It needs 5.49 N·m and grip ≥0.407. With 22.2 N retained in the travel direction at Y −263 and Z 1,016 mm, normal force drops to 70.45 N. It needs 8.17 N·m and grip ≥1.547. Even a stronger motor cannot restore this lost grip.

At right-side grip 0.20, an independently braked roller would need at least 1.22 or 3.11 N·m respectively, at its actual 32.5 mm radius, assuming ideal simultaneous modulation. This is a necessary demand only. If all right braking disappears, forcing the same deceleration entirely through the left side instead creates 22.36 or 33.28 N·m yaw. Require positive capture and independent bilateral braking through actual travel, including contact loss, jam, tire compression and worst tilt. No dynamic impact rating, service approval, fabrication or powered trial follows.

Run `python3 -B support64.py <G61 results directory>` using `mass.csv`, `paired_limit.csv`, `sill.csv`, `lip.csv` and `balance.csv`. Dimensions and load assumptions follow G61 structure, loads and stock calculations. The script independently solves the reaction boundaries and checks the reported grid counts and principal clearances.
