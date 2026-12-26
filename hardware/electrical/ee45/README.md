# EE45 • One 1,920 Wh source for the upper body

**Decision — hold the mobile design.** Keep the low N40 case and the two sleeve stops as inert packaging studies. The RSD-500C-48 is the more useful electrical bench comparison. It addresses the older 48 V output overload. The low bay occupies the Hermes chassis, the new converter also conflicts with retained parts, and the electrical and mechanical margins are insufficient for vehicle selection.

The exact H5M11-R148V documentation supports **zero guaranteed accessory allocation in this study**. The traction source remains untouched. There is no second 24 V feed in the budget. The case trade uses a separate, manufacturer-contained upper battery with no power sharing.

### Custom base handoff

Hermes is rejected. Use the G44 four-wheel reservations only to size a future test fixture. With four assumed 5 kg stations, a 5.3 kg floor and 20 kg drive bay, the G44 middle parked estimate of 97.55 kg becomes **100.31 kg** using the EE45 upper ledger. Allow at most 29.69 kg for the entire drive bay at the 110 kg project screen, including traction storage, motor controls, braking, foundations and wiring assigned there. The 9.69 kg remaining above the 20 kg allowance cannot support another 11.1 kg N40 by itself. Check which items already sit within that allowance before adding anything. The button pose has Z363.79 mm at 99.81 kg with no held object. A new base needs its own stability, contact, arrest and service evidence. There is no verified independent traction source, brake duty or rolling energy profile for that base. The following survey numbers apply only to the upper assembly.

## Full survey

The EE44 schedule preserves 24 rooms over three floors, six revisits, 60 door passages plus retries, three elevator rides, normal button operation, 111 restart allowances, 30 min delay, retreat, operator review, approved export and isolation. The full 469.38 min includes 5,892 s of scan and interaction yaw and 22,270.71 s stationary. Record inaccessible areas, missed views and fallbacks. Do not assume the mechanism has crossed a threshold, opened an actual door, handled a cable or scanned a room.

The payload dispatch budget is 1,920 × 0.75 × 0.80 = 1,152 Wh. It leaves a 288 Wh dispatch reserve within the 1,440 Wh usable quantity. Retreat and export are already in the ledger. The separate OEM comparison is 44.8 V × 29.4 Ah × 0.60 = 790.27 Wh, of which EE44 estimated 643.00 Wh adverse. That earlier estimate cannot qualify this overweight assembly or supply any upper load.

| N40 and 48 V panel converter | Payload energy | Balance after reserve |
|---|---:|---:|
| L22 estimated eccentricity, warm, 1.114 Arms stationary | 1,215.92 Wh | −63.92 Wh |
| Adverse eccentricity, warm, 2.758 Arms stationary | 1,264.62 Wh | −112.62 Wh |
| Same adverse eccentricity, 30 more minutes | 1,303.18 Wh | −151.18 Wh |
| Hot losses, high arm duty and adverse eccentricity | 1,879.08 Wh | −727.08 Wh |

The first two cases would need an average reduction of **8.17 or 14.40 W**. Holding the total mission time fixed, the 111 restart events would each need high-power intervals averaging no more than **18.84 or 10.39 seconds** instead of the full 30, with travel power and independently retained loads for the rest. These are energy break-even thresholds. Do not set a timer from them. Measure actual startup and settle energy on approved restrained equipment first. Changing conversion alone saves only 5.42 Wh versus the prior panel. Even an ideal external source covering the entire export leaves +3.50 or −39.09 Wh before the physical connector-handling challenge. No assumed power from an authorized workstation.

**Do not add the proposed N10.** Giving only the 5 V body branch its own factory 480 Wh pack yields 949.67/268.56 Wh for main/auxiliary at the lighter warm duty, leaving 202.33/19.44 Wh. The stressed adverse case misses by 436.56/0.18 Wh. A nominal 20 A converter inrush reaches the N10 two-second peak label before tolerance or fault evidence. The extra pack and 0.65 kg support allowance add 3.45 kg. Its proposed location intersects 17 parts. Neither sum of capacities nor a live swap is a solution.

At warm duty, 22 rooms leave 3.25 Wh with the lighter head moment. At adverse eccentricity 20 leave 58.80 Wh and 21 miss by 8.31 Wh. Two complete 12-room legs need 587.88 minutes before service. Even the hot adverse upper energy estimate then leaves 37.99 Wh per leg. An ideal 546 W supply would require at least 2.04 hours to replenish that leg. This is an attended fallback with repeated floor travel, a secured shutdown and approved recharge or cold service between legs. Verify the OEM energy separately. It does not meet the continuous benchmark.

## Physical consequences

- The original **57** obstructing IDs are still present in both integrations. Moving to the lower, forward-withdrawn S44 sleeve clears all 57 nominally in both. The unchanged EE44 location reproduces all 57 hits. **None of this clears the Hermes chassis.** All 16 replacement solids overlap its occupied envelope. Roll, support, insulation, mounting, source isolation and service retention remain open.
- In the rejected Hermes comparison, full S44 component accounting with L22, G44, growth and the panel variant reaches **115.01 kg maximum** and **Z319.51 mm maximum** in separate poses even with the impossibly low OEM placement. Moving the pack assembly above the deck increases the maximum to Z335.42 mm. The equivalent excess moment over Z300 is 4.06 kg·m. The lighter bare converter comparison still reaches 114.18 kg and Z333.93 mm elevated. The high button pose controls vertical moment. Rated payload and power-loss arrest are independent constraints.
- A restrained tabletop head study may proceed on paper with the separate 3.775 kg assembly plus 3.132 kg positioning fixture. Its uncertain anchors, mechanical containment, thermal path and late tool access keep actual work blocked. A logic-only evaluation using the separate Pi 4B supply with optics shuttered, mic disabled and no motor, pack, host or rotary conductors attached would require its own later authorization.

### Reproduce and review

See [interfaces.md](interfaces.md) for the geometry, support and protection decisions, [method.md](method.md) for electrical and mass calculations and [sources.md](sources.md) for supplier evidence. The 15 [delta lines](delta.csv) are excluded comparisons. No canonical change. The engineering ZIP contains only original study work under the project MIT terms. Its separate input bundle is review evidence and must not be copied into a public tree. No supplier drawings, manuals or firmware included.

Use Python 3.11 or compatible and CadQuery 2.7.0. Unpack the input bundle to provide an inputs directory next to the review scripts, or supply its absolute path. All 26 file digests are in results/pins.csv. From the directory containing the scripts, run into a fresh destination. The subdirectory name joint selects L22.

```
python -B bay.py inputs replay
python -B bay.py inputs replay/joint
python -B mass.py inputs replay
python -B power.py inputs replay
python -B verify.py replay
```

Review the CSVs against results. STEP exports may contain changing timestamps. Reopen and check geometry. The models do not operate hardware. No purchase, fabrication, supplier contact, energization, public push, data capture, live workstation connection or release.
