# R65 wheel and brake evidence

**Hold motion, fabrication and procurement.** The G62 roller is a clearance study. The S60 model changes the load path but still cannot guarantee an emergency stop. Neither earns independent stopping credit.

## G62 roller

The [BFK458-06 operating brake](https://www.kendrion.com/en/productfinder/group/product/brakes/bfk458-06-1) has a 4 N·m dynamic rating, a 10 mm hub option and a 20 W coil. [Transdrive](https://www.transdrive.co.uk/shop/products/clutches-and-brakes/lenze/lenze-brake-assemblies/type-n-fixed-torque/size-06-4nm/intorq-bfk458-type-n-size-06-4nm-24v) lists £264.16 each (£1,056.64 for four). Correct BOM line 62_E in interpretation only. The thin friction plate and long assembly kit are included. The pilot bore still needs machining and a compatible key. US delivered cost is unknown.

In G62 `design.py` and `results/brake.csv`, the brake ends and Ø10 arbor starts at |Y|197.8 mm. **Zero modeled engagement**. The Ø24 roller is a plain ring on that arbor. The two Ø19 bearings cannot establish torque transfer. The stated 25 N·m wheel torque assumes no slip through both joints and the tread. At friction 0.20, even 200 N preload caps wheel torque at **3.00 N·m**, below G62's 3.487 N·m intact growth case.

No-slip roller speed is 47.7 rpm at 60 mm/s or 218.75 rpm at 35 wheel rpm. Both are below the 6,000 rpm ceiling. The [BFK458 instructions, pp. 14–15, 24–25, 29–30 and 38–39](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK458.pdf) give reference torque at 100 rpm. The 28 ms application and 45 ms release averages use a **205 V coil** under specified conditions. Require 24 V minimum torque and delay through the actual suppressor, temperature and wear range. The safety application requires 80% characteristic torque to suffice, a qualifying rotor and a secured hub. The 5.4 mm gauge plate with clearance holes does not demonstrate the threaded support.

## Kinco integrated wheel

[Drawing 3110700186 V2.2](https://kincorobotics.com/wp-content/uploads/2026/10/CAD-2D-Models-of-iWMC05710-01230-A150-MBDT-V2.2.pdf) identifies A150-MBDT, 3.85 kg, four M6 through threads and two precision locators. [Kinco's $401–427 listing](https://kincorobotics.com/product/iwmc-series-dc-robot-motor-and-wheel-hub-for-agvs-amrs-industrial-robots-400w12nm300rpm400kg-est-payload/) mixes an A130 SKU and A150-MADT-AA040 description. Exact braked price remains open. [Manual pp. 10–11 and 53–54](https://kincorobotics.com/wp-content/uploads/2026/07/iWMC05606iWMC05710-integrated-servo-wheel-user-manual-20250915.pdf) limits rated load to six minutes per ten. Neither 12 N·m S3 nor 36.1 N·m peak establishes continuous crawl. The 2 N·m static brake and 60/20 ms component figures do not bound downstream torque or system timing. The 150 ms control delay is configurable. Compare 32.1 Arms and 48 A peak in matching units. A sine at 32.1 Arms peaks at 45.4 A. Neither is pack current.

## S60 backup option

The [BFK557-06](https://www.kendrion.com/en/productfinder/group/product/brakes/bfk557-06) is a holding brake with 100 listed emergency stops. Its [instructions, pp. 15–17](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK557-2022.09.pdf) pair 5 N·m dynamic at 100 rpm with 4 N·m static minimum. At 60 mm/s the Ø100 backup wheel would turn only 11.46 rpm after rolling contact. A 6 mm gap starts unloaded. If the brake locks before touchdown, sliding grip bounds force. The 80/100 N cases are hypotheses. Require measured pickup, load transfer and split-grip yaw before relying on either. No exact price verified.

In `fault.py` line 75 the 19 N·m assumption applies to all four main wheels even in the backup-brake coast case. The arithmetic 2 × 10 × 0.95 cannot establish that as a modulated stopping torque after loss of power or reducer separation. Separate controlled stops with live drives from passive stops with zero main-wheel credit.

G62 archive SHA-256 `1f0186243bc0e1b4b2a9785750993bc84be48769cecb12502710a38f20e17a30`. S60 pins for `design.py` and `fault.py` respectively are `fd90cbd2365df79d5eb6d8df29228c02bb2ca827c5043b280e7b2ea2cec33bd5` and `282de24ba70b818f36e48aac813381b9fca49d227cfd0be4d31eed38c951da2a`. Original analysis, public references only. No physical tests.
