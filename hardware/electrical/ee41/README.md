# EE41 | Electrical decision for a three-floor survey

**Hold all physical work.** This is an original MIT research supplement. No standing frame, load, print, fabrication, purchase, shop procedure, wiring, energization or motion is authorized. No application or control code is supplied. Each calculation row has release=0. Keep the parked vehicle, its procurement map and canonical BOM unchanged.

## Decision

1. Keep a **solid, electrically blank witness** on the inert assembly only. Use the centered, short-tail path in [service.md](service.md). The full mobile loom intersects two pieces of the support fixture. Never notch the support to fit it.
2. Keep the secured N40 as the reference for fit. For one continuous 24-room dispatch, study a **dedicated low bay for a protected 2.88 kWh class pack**, contingent on proving the load and bus window. This does not select or qualify the pack. If the chassis cannot accept the volume or wheel load, investigate an independently powered base that meets the actual door, sill and braking requirements. The comparison platform below fails the doorway screen.
3. Stop selection of the drive. G41's four-contact requirement improves the distributed uphill case, but a single edge carrying the drag and a failed brake still rule out release. An energy surplus alone cannot fix either condition.

## Comparable missions

The main comparison uses a common 42 V open-circuit, 0.35 Ω total path, +10 W continuous allowance and a separate 1 V drive protection allocation. Each line adds the battery mass change to 110 kg. The 75% usable assumption covers inaccessible energy, age and temperature together. Withhold another 20% of the usable amount at dispatch. Retreat and shutdown are explicit loads before that reserve. Negative margin means the job cannot be dispatched under the assumptions.

| Option | Mass kg | Nominal Wh | Dispatch Wh | Combined Wh | Margin Wh | Minimum drive V | Worst path W | High-use margin Wh |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| N40 | 110.0 | 1920 | 1152 | 1398.01 | −246.01 | 38.03 | 25.26 | −1289.26 |
| N50 | 112.7 | 2400 | 1440 | 1401.21 | +38.79 | 37.99 | 25.91 | −1016.21 |
| N60 | 115.5 | 2880 | 1728 | 1404.54 | +323.46 | 37.95 | 26.62 | −743.75 |

The 401.38 minute delayed case costs the N40 1161.32 Wh. Combined adds six extra contacts, yields and detours, longer elevator waits, and 30 seconds at 220 W per restart instead of 10 at 150 W. The **469.38 minute** combined case includes the complete route, export and shutdown. The high-use case keeps that schedule and increases rolling, turn, auxiliary and sensing demand. N60 high use reaches 2471.75 Wh and 53.41 W instantaneous source-path heat. It would need at least 4119.6 Wh nominal at the same load before the mass penalty of yet another pack. That is a warning about duty assumptions, not a proposal to keep upsizing.

The combined route uses three elevator rides and six car transitions, 24 rooms and six revisits, 60 doorway passes, 30 minutes additional hold, eight minutes retreat and one approved onboard export. A 630 mm vehicle allowance is inside the 4726.852 mm doorway travel and 730 mm elevator crossing at 60 mm/s. The two-second lip replaces part of each crossing. Car crossing replaces part of the 60-second approach. A 15 Hz, 848 × 480 × 4 byte equivalent stream, two 5000-point/s × 16 byte sources, 20 kB/s ancillary and 15% framing yield 173.15 GB for 6120 s. The 60 MB/s export adds 48.10 minutes. These are allocations, with no actual capture or throughput test. Keep authorization, floor and room distinct across restarts, count revisits once, retain withheld and inaccessible areas, and leave partial exports incomplete.

The phase generator extends the public EE36 study in the SPARK-1 research archive. The unavailable EE40 archive has not been reproduced. The new calculation matches the two prior numerical checkpoints. Its 70 mm wheel proxy remains a **legacy energy sensitivity only**. The four-drive comparison is separate. Replacing the base requires measured phase loads. All crest currents here are event averages and exclude capacitor inrush.

### What can change the decision

* [Events](mission/events.csv) expose each phase once per profile and pack. [Sorties](mission/sorties.csv) cover 144 combinations including 0.15 Ω, an extra 3 kg of retention, +20 W total and 1.25× traction. With those last three penalties at 0.35 Ω the N60 consumes 1527.84 Wh. Its margins are +200.16, +84.96 and −30.24 Wh at 75%, 70% and 65% usable respectively. None of the 144 cases clears both the legacy drive and voltage screen. The 40 V downstream floor is a design requirement used for comparison, distinct from BMS trip.
* [Replacement limits](mission/replacement.csv) strip out the old traction term. After 682.10 Wh of stationary phases, the 2.816 h moving interval still requires 199.92 W of assumed service, brakes and overhead. At 0.35 Ω, even zero new traction leaves the N40 short 118.46 Wh. N60 supports at most 139.97 W constant traction by energy alone. The 41 V pre-block minimum from 42 V admits only 117.14 W **total** at 0.35 Ω, insufficient even for moving auxiliaries. At 0.15 Ω, N60's corresponding energy ceiling is 159.62 W, but its voltage ceiling is 71.33 W traction. Variable loads add losses. Negative ceilings indicate an impossible baseline. A full-load resistance bound, cell voltage versus remaining energy and thermal derating must be measured at the same time. Higher dispatch cutoffs also reduce usable energy.
* An independent base with its own protected source, brakes and controller would leave 937.45 Wh on N40 for the combined payload, including all restarts. Its bus still dips to 39.987 V at 0.35 Ω. At 0.15 Ω this becomes 41.16 V. Base energy is excluded here and must independently cover the route, load and emergency reserve. No cross-feed or paralleling.
* [Attended fallback](mission/fallback.csv) splits into two 12-room tours from the middle floor with four total rides and a fresh start, corridor and retreat each time. Vary all seven revisit splits and which tour absorbs the long hold. N40 combined uses 1586.89 Wh in 534.21 powered minutes, worst leg 943.57 Wh, minimum margin 208.43 Wh. A second fully charged N40 offboard avoids charging delay only if a separately engineered cold exchange is approved. Adding a provisional 20–45 minute supervised intervention gives 554–579 minutes plus any queue. No swap time has been measured. A single-pack recharge has a 1.18–1.62 h ideal lower bound at 546 W plus a separate 30 minute manual allowance, taper, thermal recovery and handling. High-use N40 fails all splits. Neither fallback is uninterrupted autonomy.
* See [power.md](power.md) for source data, electrical and stopping evidence and [delta.csv](delta.csv) for mutually exclusive comparisons. No prices are committed or summed into the vehicle.

## Replay and provenance

Use Python 3.11+ with CadQuery 2.7.0, without optimization. Run from this directory with separate empty output directories. S40 is the reviewed original study archive containing the parked S39 assembly. S41 and G41 arguments are their results directories. The scripts pin input SHA-256 digests. No supplier drawings, downloaded models or manuals are embedded. All exported solids are original design gauges. Upstream research arithmetic derives from the [public MIT studies](https://github.com/tysonalcorn/SPARK-1/tree/research/r39-reviewed-studies). Use the archived tables and check script without outside inputs if peer studies are temporarily unavailable.

    python -B mission.py out/mission
    python -B budget.py out/mission
    python -B drive.py G41_results out/g41
    python -B geometry.py S40_review.zip out/fit
    python -B peer.py S41_results out/fit out/peer
    python -B joint.py S41_results G41_results out/fit out/peer
    python -B fixture.py S41_results G41_results out/fit out/peer
    python -B verify.py .

Rerun the last check against out after rebuilding. CAD exports can differ in timestamps or underlying kernel representation. Compare solid counts, identifiers, dimensions, volumes and collision tables. All negative controls must remain visible. No independent review or physical validation is claimed.
