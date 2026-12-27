# EE59 · Can two protected modules support a complete survey?

**Keep this as an industrial comparison. Reject the current installation.** The nominal specific energy is attractive but the [air, retention and charging interface](fit61.md) breaks the assumed architecture. An OEM-approved integration path for a home-assembled robot is unresolved.

## Source limits

The [VARTA 56654799092 sheet](https://catalogue.texim-europe.com/getfile.ashx?id=143648) differentiates 29 Ah rated and 32 Ah design. Its 1,658 Wh typical figure does not set the reserve. The sheet describes an OEM product and excludes the stated consumer e-mobility and road uses. Minimum quantities, permissible indoor mobile use, service, matched packs, replacement and warranty need confirmation for this application. Two reseller listings or a charger family reference cannot grant that approval.

The [V8 handbook](https://www.varta-ag.com/fileadmin/varta_storage/downloads/products/power/ASB/VARTA_Handbook_EasyBlade-V8.pdf) identifies the Delta MOOV air family, 50 mm clearance at both air ends, filtered circulation and CAN-controlled charging. Exact 48 V part, software revision, module count, termination, connection order, charge authority, thermal interface and faults still need written compatibility. Use the lower documented limits until the short-duration current and shutdown timing discrepancies are resolved. No series, live exchange, unattended charging or regenerating into an isolated or full pack is assumed acceptable.

## Independent reconstruction

* The A36 proxy at 112.204 kg trades two 6 kg debits for two 9.6 kg ones and 2.229 kg of reservations. The result is 121.633 kg before missing hardware. This is the EE59 mass-only comparison. The G58 smaller bridge with a different head and growth allowance reaches 125.387 kg. Neither mass belongs to OEM56.
* The 51.8 V model supplies 29 × 51.8 × 0.8 health × 0.85 temperature × 0.8 retained operating fraction = 817.197 Wh per module. At equal share the 1,500.91 Wh mixed three-hour example leaves 66.74 Wh per module. A 55% heavy share needs 825.50 Wh and fails. The maximum allowed share for this case is 54.45%. The four-hour example is short by 183.22 Wh per module. Actual deliverable Wh, share and efficiency have to be measured under load.
* The 717.13 W upper plus 815.09 W propulsion proxy draws 18.24 A each at equal share and 42 V. Peer isolation raises that to 36.48 A on the survivor, beyond 31 A continuous. At that load the independent 31 A screen needs at least 49.43 V. A short pulse rating alone cannot guarantee an orderly stop, restart inhibit or branch selectivity. Require hard limit and safe arrest without either source. The older A36 pickup of 101.86 W also misses the 25 W yaw allocation. C37 has a separate unresolved pulse.
* EE59 lists a historical pair with chargers at USD 1,299.98, six extra packs at USD 3,899.94, an industrial pair at EUR 1,790 and a separate wired option at EUR 2,388. These are mutually exclusive comparisons, excluding the actual robot dock, power electronics, mounting, protection, qualification and US landed cost. No currency conversion or vehicle total is implied.

## Mission and return

The 469-minute example spans three floors and 24 rooms. At 4,235.61 Wh against 1,634.39 usable, the uninterrupted case fails by 2,601 Wh. The route quantities come from the prior event model. The independent [calendar](power61.txt) tries every contiguous positive split of the same ordered visits into three, four and five legs. It returns to ground for intermediate charges, allows two minutes per side trip, six minutes of setup per recharge, and one 30-minute delay on the heaviest leg for reserve and on a non-final leg for elapsed time. No final recharge. The illustrative net charging rate is 85% of the lesser of 1 kW and 42 V × 10.3 A divided by the heavier share, less 45 W auxiliaries. The 42 V conversion is a power sensitivity, not a pack cutoff setting.

| Mean modeled V | Heavier share | Quickest viable example within the enumerated splits | Occupied time | Smallest heavy-side margin |
|---|---|---|---|---|
| 51.8 | 50% | 8 / 8 / 2 / 6 | 885.66 min | 12.58 Wh |
| 51.8 | 55% | 7 / 6 / 6 / 5 | 953.34 min | 40.94 Wh |
| 48 | 55% | 4 / 6 / 6 / 4 / 4 | 1,025.85 min | 31.32 Wh |
| 42 | 55% | 6 / 5 / 5 / 5 / 3 | 1,039.77 min | 16.24 Wh |

No three-leg split works in the modeled range. The inherited 7 / 7 / 6 / 4 split reproduces 931.79 min at equal share. The faster equal-share plan has little room for a second delay. None models charge taper, conditioning, queues, changing routes after denial or energy lost to redocking. A real autonomous return strategy must demonstrate safe low-energy retreat from each allowed room, permission to use each connection in both directions, calibrated reserve including alternate routes, manufacturer-supported unattended charging, and positive stop on missing authorization or docking faults. Until then, attended service is only a reduced-scope fallback.

