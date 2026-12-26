# Reproduce the study

Design comparison only. All EE48 code is offline geometry, tabulation and assertion checks. No firmware, application, live battery or operating controls. MIT for original contributions. Do not distribute vendor assets with this material.

Extract SPARK-1-EE48-review.zip, change to hardware/electrical/ee48 and point CONTEXT at the unmodified SPARK-1-EE48-context.zip. Tested with Python and CadQuery 2.7. Use a fresh copy. STEP header time and exporter ordering may differ. Verify numerical tables and import counts.

```sh
python -B carrier.py "$CONTEXT"
python -B power.py "$CONTEXT"
python -B limits.py "$CONTEXT"
python -B choices.py "$CONTEXT"
python -B verify.py "$CONTEXT"
```

Sidecar SHA-256 09b7b0081502118be679bd42a256a8e8c332e1537bb932f38a62529649a7ad9c. Exact archived G47 results/vehicle.brep and matching vehicle.csv order, loaded_D receiver, dimensional and mass data, EE47 stages and upper tables. The copied G47 members were checked against SPARK-1-G47-frozen.zip SHA-256 b74b5a1e2d95667f8cac7e171d08bb09d81f93a345d957371547123f280e2915. EE47 review archive SHA-256 cb3734baf25949587e046c03c0b27e0b5b336dd5626fc36b0fca8c5243dd5e6a supplies the power stages, upper and local phase.csv data. L25 comparison parameters from INTERFACE.md, MOTION.md and totals.csv in SPARK-1-L25-review.zip SHA-256 c9224718bc0c01d5d289600bf1af2fe98c289028e1e92da3034459105b56c1b5. Panel-only and hub are accounting adjustments. The lower sensor/arm geometry is the unchanged G47 input.

Read carrier.py with the G47 occurrence order. Select exactly the 32 D IDs from cart_mass. Substitute the D deck and fore skin, preserve guide updates and U raised boots. EE48-cassette.step is the unloaded-fixture cassette including inert battery. EE48-exit.step adds the shaped lead stub, slotted skin and deck. EE48-transfer.step is the separate 240 mm offboard position. These are alternative views of one cassette. Ordered components including inactive fixture positions do not make an order list. Only service gauges are included. Checks use broad bounding-box rejection, exact Boolean volume above 0.0001 mm³ on survivors, and explicitly separate negative controls. Tangency is not clearance. No tolerance stack, articulation, cable compliance or load rating can be inferred.

power.py replays the G47 torque screen, adds the D alternative and independent U stationary calculation, then produces stage energy, hot resistance and scheduling sensitivities. No actual SOC-vs-load lookup is available. The legacy additive late budget contains detours after isolation on paper. The desk variant performs them before isolation, then budgets a separate approved export. Plan no edits to customer data, and no cable travel. Result codes are local comparisons only. In legs.csv UA and DA mean integrated ampere-hours. D_point is a power screen during the modeled phases only. The isolated compare in source.csv uses 160 W fixed loads while duty.csv retains actual scenario floors and the greater assumed draw. Peak_upper is a separate simultaneous challenge, not added again to energy. Contact heating, conversion fault and L25 comparisons use limits.py. L25 classes s1, s2, s3 and current_scale use respective idle/moving pairs 3/25, 6/50, 10/95 and 10/196.8 W, including hypothetical brake allowance. Remove the prior yaw and brake terms before replacement. Split adds a second converter loss model. choices.py uses the same nominal loading and 46 V sensitivity in both width cases to isolate the energy threshold. It does not claim that the two resistance curves coincide.

Time and money estimates, kit count, carrier grams and source limits are conditional. Human service time does not include transport to a remote charger or late operator arrival. The separate 58.10 minute stationary desk interval can use a precharged U pack, with traction source isolated. The scheduling calculation conservatively rotates complete pairs. The device remains parked.
