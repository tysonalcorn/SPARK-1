# EE44 • 24-room power and packaging decision

**Hold the complete vehicle.** For the next integrated study reserve a low, serviceable N40 compartment and separate protected rails only if the chassis is redesigned. Keep the current OEM battery dedicated to traction until the accessory and shutdown interface is qualified. No N40, B60, motor or commercial base is selected. The hardware can progress as a restrained inert head fixture. A powered tabletop evaluation is a future, separate gate.

## What changes the answer

Using the 48 V H5M11-R148V data and the provisional lighter head, the smallest tested single payload battery with a promising energy balance is 1,920 Wh. A focused redesign would need **all** of these changes.

1. Provide a qualified accessory for the body processor and storage or save at least 54.74 Wh elsewhere. Supplying only those two loads from the base costs 110.30 Wh there. Moving all the 5 V electronics instead exhausts the stressed base budget by 131.83 Wh. Do not connect the two batteries together.
2. Limit the **stationary yaw** load and retain independent mechanical restraint. Even with that accessory split, full scan and interaction duty leaves 45.96 Wh for all payload uncertainties. A 3 A RMS stationary hold exhausts it by 30.46 Wh. No energy credit for a reduced field of view. Check heat, brake power and the complete view plan.
3. Change the lower frame, connector path and converter station. The N40 service sweep intersects 57 parts. Its simultaneous challenge drives the load terminal below 40 V. The calculated gross mass still puts the center of gravity above the manufacturer's recommendation in the distributed case. A lower pack alone cannot cure the other failures.
4. Resolve the elbow, sustained drive and loss-of-power arrest before counting any reachable room as serviced. The existing elbow exceeds its reference in all 37 pull samples with a 250 g end assembly. The base can be pushed after normal shutdown. Neither power loss nor a failed brake has a qualified hold.

### Full mission, reserve preserved

The 469.38 min benchmark includes 24 unique rooms over three floors, six revisits, 60 door passages, six additional contacts, six button engagements, three elevator trips, 111 half-minute restart allowances, one 30 min delay, detour, yield, 8 min retreat, review, 48.10 min of authorized export and final isolation. Export of the illustrative 173.15 GB remains on battery. Repeated door approaches are counted once in the phase ledger. No credit for a dock, opportunity charge, operator swap, or regeneration.

Use 75% usable energy and retain 20% **of that usable energy** after the route including retreat. N40 dispatch is 1,152 Wh, with 288 Wh held back from 1,440 Wh usable. The OEM dispatch ceiling is 790.27 Wh on the lower 44.8 V × 29.4 Ah specification. The nominal base calculation is 32 W for 7.823 h plus 30 W for 5.155 h of active movement. The adverse base sensitivity uses 42 W plus 61 W for the same active fraction. These are arithmetic comparisons. Actual floor, incline, mounted load, idle, door forces, starts, onboard controller consumption, docking and emergency stop can change both duty and peak. No measured mapping or traction endurance.

| Upper duty with provisional L22 at thermal index 1 | Payload Wh | N40 balance Wh | Adverse OEM balance Wh |
|---|---:|---:|---:|
| Guarded, all payload on N40 | 1,148.92 | +3.08 | +147.27 |
| Guarded, CPU and SSD on approved accessory if available | 1,048.41 | +103.59 | +36.97 |
| All scan time yawing, other yaw omitted, CPU split | 1,088.11 | +63.89 | +36.97 |
| All scan time plus interaction yaw, independent | 1,206.74 | −54.74 | +147.27 |
| All scan time plus interaction yaw, CPU split | 1,106.04 | +45.96 | +36.97 |
| As above with 3 A RMS yaw hold | 1,182.46 | −30.46 | +36.97 |
| Adverse arm, conversion and active yaw, CPU split | 1,605.76 | −453.76 | +36.97 |

These are conditional values at 42 V open circuit and the **target** path resistance. The unverified passive restraint uses zero electric holding power in all but the hold row. The stronger coverage duty adds 3,960 yaw seconds to the guarded plan. Missing views, time synchronization, scan blur, glare and missing floors still require validation. The full scan plus interaction case has only 5.88 W of average source headroom. Its worst thermal sensitivity misses by 13.38 Wh even without holding current. The more economical guarded case with 65% usable capacity misses by 50.01 Wh. Another 30 min and 10 W continuous payload overhead change that guarded balance to −9.48 Wh. Another hour alone leaves the adverse base 12.98 Wh short. Do not transfer surplus energy between columns.

### Alternative outings

In the guarded CPU split with only the scheduled sweeps, 960/1,200/1,440/1,920 Wh cover at most 10/14/18/24 rooms by energy in the same three-floor framework. On the higher resistance branch none meets the 40 V criterion. Under the more complete continuous scan plus interaction case, two *separate* 12-room trips with independent supplies would each need 708.85 Wh payload and 381.02 Wh adverse base. Two N25 packs, only one onboard, leave 11.15 Wh each. Two N30 leave 155.15 Wh each but their charger is unresolved. The OEM pack then has 28.23 Wh left across both trips before any additional stop. The CPU split instead leaves the OEM pack 104.07 Wh short across those trips. Two outings take 9.80 h before service, repositioning or charging. A dedicated N25 at 273 W would need at least 2.60 h just to replenish one outing. Pack charging must include taper, losses, cooling and documented completion. Treat this as an attended contingency only. The split trips repeat localization, time allowances, rides and retreat. No hot swap.

## Use and provenance

Read [engineering.md](engineering.md), [evidence.md](evidence.md) and [delta.csv](delta.csv). The package is original MIT research for independent review. Digital models only. No procurement, fabrication, charging, connection, live operation, customer software, external publication or change to the canonical BOM. Upstream technical references retain their own terms.

Run with Python 3.11 or compatible and CadQuery 2.7.0. Copy the six controlled archives with the exact basenames and digests in results/inputs.csv to a sibling directory called inputs. From this directory, use a new output directory.

```
python -B current.py inputs rebuilt
python -B bay.py inputs rebuilt
python -B service.py inputs rebuilt
python -B large.py inputs rebuilt
python -B verify.py rebuilt
```

current.py imports duty.py, which also creates the L21 comparison. All scripts use offline local files. No motor commands or field data. Compare CSV bytes, STEP count and valid positive-volume gauge solids. STEP timestamps can change. The analytical head substitution uses the recorded L22 values in current.py. All body collision tests deliberately use the last integrated L21 geometry. There is no L22 fit claim. The input cell ranges, assumptions and interpretation are in engineering.md.
