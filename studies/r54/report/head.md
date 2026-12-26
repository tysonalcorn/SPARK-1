# R54 independent L28 head check

**Use the stationary seat for mass comparison only.** Retain the separate eye cradle, camera and shutter. Neither their motion nor neck yaw is qualified. The L28 README mislabels 1219.2 mm as crown height. In body.csv it is the antenna cap. The lid is at 1139.7 mm and the highest nonmast buttons reach 1141.35 mm.

Run `python3 -B head.py` in this folder with CadQuery 2.7 and extracted L28 files alongside it in ../L28. See [results](head.txt). Removing 44 entries and retaining 670 yields 4.613 kg with the fixed kit, saving 1.549 kg on S48. That gives 104.072 kg loaded, Z 345.74 mm, or 107.288 kg including added electrical provisions. Comparable moving designs exceed 111 kg with those provisions. These figures apply to the S48 ledger only.

## Access and retention

All six axial tool and insertion gauges hit the roof. All tie heads clash within 4 mm upward travel. Require supported access before roof closure and separate capture before removal. The separate raised case adds 10.14 g to the carrier and restores equivalent surrounding metal from 6 to 10.5 mm at both ports. Thread engagement remains unknown. Both 8 mm gauges clear centered at Z 890.5 but clash when raised 0.51 mm. A centered 10 mm gauge fails. Validate actual terminals, insulation, strain relief and bend space.

The fixed and locked ledges interfere at 0.81 mm lift and 0.26° yaw. Limited yaw hits at 40.26°. At the high load, reversal across 0.50–0.52° lash with one dog and 0.1 mm assumed compliance gives 5.48–5.68 kN versus 3.03 kN from center. A 0.8 mm axial fall with 0.25 mm stroke gives 2.88 kN and roughly 858 MPa at one surviving M4 before preload. Verify load sharing, actual stiffness and independent restraint beyond the shared foundation.

## Stopping limits

Of 360 cases, 180 cannot arrest under sustained torque and 48 more reach at least 10°. At 0.09 kg m², 4.24 Nm external torque and 9 Nm braking, the delay limit for 10° is 60.40 ms at 1 rpm and 56.12 ms at 3 rpm. At 6.3 Nm these fall to 47.02 and 42.70 ms. [Mayr B.8981.EN pp 15–18](https://mayr.com.sg/wp-content/uploads/2025/03/b.8981_Cobot.en_.pdf) gives cold mean switching times and a hot torque reduction. Require worst-case installed timing, torque, magnetic spacing and thermal evidence. [Kollmorgen pp 46–47](https://www.kollmorgen.com/sites/default/files/2025-12/TBM2G-KM_SG_00396_RevB_EN.pdf) uses a specific aluminum heat sink for the 2.4 Nm rating. Sleeve cooling is unresolved. [IKO](https://www.ikont.co.jp/global_data/download/pdf_catalog/cat57151.pdf) static rating 27.7 kN gives adjusted factor 3.405 with assumed 87.5 mm rolling pitch. Below 74.84 mm the screen fails 3. Confirm actual pitch and seat support.

Digital evidence only. No fabrication, lifting, power or operation approval.
