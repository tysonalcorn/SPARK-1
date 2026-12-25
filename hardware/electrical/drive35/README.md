# EE35 • Drive power and survey endurance

**Decision for independent review only. Keep every energy source disconnected.** No assembly, battery handling, charge, startup, movement, site access or export clearance. This original MIT study leaves the current vehicle, procurement roll-up and CAD unchanged.

## Architecture worth testing

Retain the two 140 mm Nanotec wheels for a restrained, level-floor study. Evaluate **one protected 48 V, 20 Ah pack on the vehicle**, an isolated 24 V service supply, an independently interrupted traction bus and a separate arrest-protected arm branch. Keeping traction off the previous 24 V converter removes its 85 W constraint and its unqualified turn-on path. This is a new architecture requiring a replacement keyed cassette and power panel. Cross-connecting it to current 24 V parts would be hazardous.

At 42 V open circuit and 350 mΩ assumed total path resistance, all 48 mass cases meet the new rolling arithmetic. None clears the loaded voltage floor at 40 V with that resistance. Holding the previous 85 W traction allocation would fail all 48. **No tested drive clears the 90% driven-axle, 6.35 mm sill requirement on nominal torque.** This blocks the elevator benchmark even if energy is available. Current, retention and startup limits below also block release.

| Largest N20 case at 42 V | Terminal load W | Battery A | Loaded V | Interpretation |
|---|---:|---:|---:|---|
| Standing survey |146.73|3.60|40.74|Both scanners active|
| Rolling, 122.05 W paired allowance |354.45|9.14|38.80|Compare 10 A nominal|
| 150 W scrub challenge |382.40|9.93|38.53|Only 0.074 A nominal margin|
| Stationary arm interaction |280.18|7.09|39.52|Demand placeholder only|
| Rolling and arm together |472.34|12.56|37.60|Prohibited, independent cross-inhibit required|

The 20 A pack maximum and BMS do not enforce a 10 A design target. At 350 mΩ and 10 A, the 42 V source supports 385 W. The [additional 4 kg sensitivity](mass_challenge.csv) brings the heaviest rolling case to 359.74 W and 9.28 A. A coincident arm fault then needs 12.72 A at 37.55 V. Theoretical headroom at scrub is only 2.60 W. Cable, clamp, switch and pack losses must all fit the assumed path. Verify the full discharge curve, temperatures and a working protection band before accepting any operating point. See [hardware and fault paths](hardware.md), [mechanical changes](fit.md) and [procedure](verify.md).

## How many starts

One cold start per charged pack, one installed at a time. The 960 Wh label yields **720 Wh usable** at the assumed 75% availability and **576 Wh dispatchable** after protecting 20% of usable (144 Wh) per start. Each outing already includes one planned retreat. Leave the protected energy untouched for unplanned recovery. Never pool margin across packs. The loaded 38 V planning floor, cold/age loss and current limit can cut usable energy before a low-voltage shutdown. The assumed 75% has no measured support yet.

| Three floors, 24 distinct rooms | Starts | Tightest modeled margin beyond reserve | Conditions |
|---|---:|---:|---|
| Regular, three revisits |2|+35.92 Wh|Door movement included in travel|
| Same, charge each crossing separately |2|−95.84 Wh|42.351 s per door plus 12.167 s per elevator entry or exit|
| Delayed, six revisits, one extra 30 min wait and last-leg export |3|−5.76 Wh|32/48 pass with travel already included, last-leg data only|
| Same plus full approach and return paths |3|−221.80 Wh|96.781 s per door plus lift transitions|
| Four progressive starts, single wait on worst leg, full final export |4|−61.87 Wh|All paths extra|
| **Five progressive starts with the same obligations** |**5**|**+32.17 Wh**|All paths extra, operator at each checkpoint|
| Six starts, extra wait and per-leg export on every outing |6|+20.16 Wh|Repeated staging returns and full paths extra|

Progressive rows add a 4 kg drive-mass challenge. Other rows carry the revised WD mass including L11. The progression deliberately changes floor travel and export scope. These are the high-load screens at 42 V, 350 mΩ, with 25% of rolling time at 150 W. Lower-duty [summary.csv](summary.csv) uses 46 V and all routes included, and should not be substituted for the table above. [decision.csv](decision.csv) compares the four route interpretations. Scheduled holds, safe staging and authorized elevator use are assumed for timing only. [progress.csv](progress.csv) isolates a forward progression without repeated returns to a ground-floor base.

**Preferred study for the long route** — five starts, 5/5/5/5/4 rooms, with 2/1/1/1/1 revisits. Traverse floors 1 → 2 → 3 → 1. Leg 1 stays on floor 1. Leg 2 finishes the three remaining ground-floor rooms and surveys two on floor 2. Leg 3 surveys five on floor 2. Leg 4 finishes floor 2 and covers four on floor 3. Leg 5 finishes floor 3 and returns. No cold start can restore a previous motion grant. The operator must be able to stage supports and spares safely at each stop. A cold checkpoint restores the correct unique floor and room and rechecks authorization and localization. If that service arrangement is unavailable, this schedule fails.

In the heaviest case, one additional 30-minute delay on the worst leg costs 75.64 Wh. The full mission needs 2,322 Wh, 511.10 energized minutes and four assumed ten-minute cold exchanges. The longest leg needs 543.83 Wh. That requires at least 70.81% label energy deliverable above all cutoff boundaries before reserving 20%. A five-minute or twenty-minute service interval per exchange would give 531.10 or 591.10 minutes elapsed. No mid-mission recharging credit.

A four-start alternative is worth qualification if measured travel supports 75 W for 90% of movement, 150 W for 10%, with 40% of each scan stationary and mechanically held. Its calculated worst margin is +18.64 Wh. Prove unchanged room coverage, stopping and restart duty or discard that reduction. Neither the stated 75 W nor a repeated brake duty cycle has been validated. A six-start plan is an extreme sensitivity, not a recommendation to buy six packs.

## Time and data contract

The staged EE34 timing rows retain 60 s corridor, 150 s scan, 60 s review and two 30 s ordinary door contacts per room. Add two five-second waits per visit, 180 s revisit scans with fresh contacts, 120 s total approach and exit, two 20 s button contacts and 120 or 360 s wait per lift. A protected transition is budgeted at 150 W × 10 s regular or 220 W × 30 s delayed, twice per room, revisit and elevator leg. These are energy placeholders for isolated transitions. A new motion grant always needs physical proof. Each outing includes 180 s boot, 300 s localization, 480 s planned return to a safe stop, 300 s coverage review and 120 s to save state and isolate. Only the explicit delay is added to [progress_phases.csv](progress_phases.csv), shown separately in [progress.csv](progress.csv).

The two body-fixed scanners, D455, host storage, head Ethernet, audio and independent sensing remain in scope. The data estimate is 848 × 480 × 4 bytes × 15 Hz plus two 5,000-point/s channels at 16 bytes per point and 20 kB/s ancillary data, with 15% overhead. This gives 28.29 MB/s and about 173 GB over 6,120 s capturing and processing. Allow 48.10 minutes at a hypothetical 60 MB/s net local export. The 60 W onboard export budget assumes motion, imaging and high-demand rails are isolated and only host, storage, interlock and the authorized transport stay active. Verify USB, storage, cooling, consent and end-to-end speed in the final configuration. Higher frame rates, head streams, future Thor, an optional 3D scanner and new recording duties need separate energy, time and storage budgets.

Autonomous survey remains a future goal. Use only expressly authorized areas and ordinary controls, respect bystanders, allow doors to reclose and latch, never obstruct egress, and mark inaccessible rooms. A door requiring simultaneous traction and arm work is out of scope for this circuit. No lock, closer or emergency-control bypass. Keep camera shutters, mic mute and separate host identification, video, HID and data disconnects physically closed or disconnected as appropriate. Require consent and visible indication for each function. Never drive with a tether. Never label a partial transfer final. No operating software is included.

## Cost boundary

[delta.csv](delta.csv) contains conditional replacements and comparisons only. The retained PWR-01 reference price happens to equal that of the 960 Wh alternative. Do not count both. The proposed charger replaces PWR-03 and the prior PWR-04, PWR-06 and PWR-11 selections cannot be carried into the new topology. Existing PWR-07 downstream converters still require qualification. Keep comparison-only E-BASE rows outside the public installed total.

| Precharged N20 inventory | Offboard spares | Packs plus one 3 A charger, USD |
|---:|---:|---:|
|2|1|866.97|
|3|2|1,286.96|
|4|3|1,706.95|
|5|4|2,126.94|
|6|5|2,546.93|

Roboteq, PULS and ODrive references sum to $1,311 separately. These prices exclude all replacement carriers, spares handling, protection, fuseholders, brake hardware, cables, mounting, engineering, test equipment, freight, tax and sourcing uncertainty. They do not establish the cost of a finished vehicle. No procurement or publication approval.

### Do not blend fabrication scenarios

The existing [allowance sheet](../../../procurement/allowances.csv) covers $418.72 for stationary LOT-BATTERY only. Replace it with an open value for the keyed mobile cradle, independent capture, offboard supports and any per-spare carriers. It cannot be charged on top of a new cradle. Similarly the $10.62 mobility amount covers small hardware only. If the wheel survives review, one future inquiry covers two E-MOTOR wheels and two each of E-X1 and E-X2. No inquiry has been sent.

The old unquoted LOT-ARM $1,643.63, LOT-BASE $1,582.66 and LOT-POST $1,446.67 sum to $4,672.96 or 50.8% of the $9,196.34 partial shop scenario. Defer any savings claim until design review. Compare bought-in supported brake and drive subassemblies against machining the heel replacement, supplier-cut and keyed profiles against local secondary machining, and a purchased restrained arm against machined arm interfaces plus separate arrest. Do not price STR-03 upright material twice. Home work could include keyed bolted integration of prequalified modules and factory harnesses. Precision keyways, brake alignment, machined journals, structural proof loads and energy-system qualification need appropriately equipped providers or facilities. No approved heel or arm arrest exists.
