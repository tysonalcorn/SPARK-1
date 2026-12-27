# Source and price boundaries

The five input archives are identified in [sources.csv](../sources.csv). The public selection contains project-authored tables and independent calculations. Manufacturer drawings and manuals remain at their sources. These figures are engineering comparisons. No supplier outreach, order, interface approval or physical qualification.

## Wheel and brake

The [Kinco iWMC05710-01230-A150-MBDT drawing, revision 2.2](https://kincorobotics.com/wp-content/uploads/2026/10/CAD-2D-Models-of-iWMC05710-01230-A150-MBDT-V2.2.pdf) identifies the 150 × 35 mm wheel, 3.85 kg unit, 48 V supply and separate 24 V control. The output row gives 12 N·m at 300 rpm with S3 duty. The reducer row lists 15 N·m rated, 45 N·m maximum and radial/axial limits of 2,500/500 N. These different rows cannot be interchanged. At 60 mm/s an unloaded wheel with 75 mm radius turns only 7.64 rpm. Require a validated torque and heat curve at that speed and a separate stall strategy. The 10 A rated and 32.1 A maximum motor figures do not specify the complete DC bus transient.

The brake row gives 24 V, 2 N·m static, 60 ms application and 20 ms release. The reference plane, dynamic work, response distribution, output torque after separation and independent reaction path remain unproven. Do not multiply a static figure by the gear ratio to assert a dynamic safety stop. Treat S63's assumed wheel-side values as scenarios. The [Kinco domestic reference](https://mall.kinco.cn/product/detail/350835567) at CNY 2,279 per unit comes from the frozen price study. The price and availability were not independently confirmed as a current offer.

## One arm, two lists

The [public arm size change](https://github.com/tysonalcorn/SPARK-1/blob/9e360bd69fd934ac3db8ad5fab34631f86e415ec/studies/g46/arm.md) and [native L44 readback](native68.txt) support comparing 90/80/52 mm envelope sizes. EE67 and G66 carry the old 80/70/52 mm size costs. The [canonical register](https://github.com/tysonalcorn/SPARK-1/blob/111f0800b9665d278829ec153df25a1536158e7b/BOM.csv) is a separate parked accounting basis.

The comparison changes the shoulder to [90 mm](https://store.leadshine.com/products/hj2-90f101d24-bk-ec-harmonic-integrated-actuator) at USD 859 and elbow to [80 mm](https://store.leadshine.com/products/hj2-80f101d24-bk-ec-harmonic-integrated-actuator) at USD 799, retiring the [70 mm](https://store.leadshine.com/products/hj2-70f101d24-bk-ec-harmonic-integrated-actuator) USD 729 line and moving the prior 80 mm reference. The wrist retains USD 669 as a historical comparison. The resulting USD 2,327 replaces USD 2,197. **S63 already includes the USD 130 correction.** Approval would require design-specific flange, wiring, overhung load, arrest and input-power checks. Housing diameters alone do not identify a fitted actuator.

The two C1 rangefinders budgeted in E-SENS-02 remain provisional. Only one exact axis-aligned envelope matched in both L44 comparisons and S63-P. Keep the second price allowance pending an actual front mount, sightline, cable and access check. The rear-facing depth envelope alone cannot establish forward coverage. Separate head and body computers and the local yaw, mast and audio controllers have different assignments. Do not collapse them merely because board names recur.

## Deduplication

Treat CR, UK, G66 and S63 as alternatives. Remove the entire old head group before inserting a replacement head, including its support, drive, audio and related shop allowances. Retire EUR 3.70 with the priced L42 group. Keep the two power units and the four integrated wheels once each. Do not sum shared stock by occurrence count. A scope assignment to S66 is an unresolved cross-reference, never a free part. No currency conversions or total landed cost are implied.
