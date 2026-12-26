# SPARK-1 · R50 independent review

**Retain the narrow S46 exterior as parked CAD. Do not authorize buying, fabrication, lifting, service, charging, motion or powered tests.** The split volume is useful for design. The roller load path is open, the electrical layout lacks controller space at the assigned locations, and the fitted modules obstruct their tray fasteners. The studies are separate alternatives. S30 and its canonical BOM stay unchanged.

## Decisions for the next revision

1. **Correct roller retention before relying on stability.** The Ø18 screw head clears the Ø26.3 cheek bore with 4.15 mm radial space. A CAD sweep supports no positive local clamp. Until a retained metal load path, independent axial capture and dynamic reaction tests exist, remove roller credit. At the parked electrical mass, losing the front-right contact puts the projection 33.37 mm outside the three-wheel triangle on level ground. No roller, parked motor or panel is a qualified brake. A statically admissible 53% corner load requires 24.50 N·m on the modeled 6.35 mm lip, above both the 23.6 study and 24 family values. See [drive review](drive.md).
2. **Choose a controller and retention layout before adding battery capacity.** The 16 new electrical gauges fit nominally. In a separate counterfactual, all 24 borrowed EE47-A objects were tested at the centers used for the S46-D mass allowance. Seventeen conflict with 29 installed bodies in 137 pairs. Each iGVD gauge intersects the capped H20 by 304,266 mm³. The four controllers cannot occupy their assigned positions. These conflicts are with proposed additions absent from the 2,077-body model. Retain the H20 only as a capped fit reference. A controller carrier and positively restrained blind-side tray interface should be designed together before increasing pod width. [Per-pair evidence](controller-replay.csv).
3. **Resolve the service sequence.** All eight M4 driver cylinders cross modules. A module must rise at least 101 mm to clear the outer wall on an upright lateral exit. On the arm side the first vertical stops occur after just 44 and 51 mm. Both opposite-side module boxes clear the modeled 106 mm up and 350 mm out after removing the electrical and top-shell reservations. The alternative of taking posts with a loaded tray leaves every M6 tool path blocked by P9 and the middle door. Require independent supports and externally accessible metal captures, with the cable assembly and disconnected leads parked. No loaded exit has been established. [Clearance details](PACKAGING.md).
4. **Correct power assumptions.** S46 split and EE47-D captions should read +3 W per independent supply. Adding 3 W per wheel instead raises warm three-hour traction use from 4.419 to 5.001 Ah versus 5.4 Ah nominal dispatch or 4.2 Ah reduced. Four-hour and continuous 469-minute operation fail. Two six-leg points that appear acceptable by aggregate checks fall to 9.698 V on the weaker block. Both upper peak cases miss 40 V. The staged, staffed scenarios assume availability, safe isolation and unverified charging curves. They cannot substantiate unattended navigation, door use, elevators or survey completion. [Power evidence and sources](power.md).
5. **Keep 90 mm shoulder and L25 motion as separate sensitivities.** The slower shoulder rating exceeds the static model demand, while the faster point does not. Open-stage access clears 40 tools, but 38 paths hit late. Independent fall capture is absent. L25 resolves the 80 selected near-seat rigid panel pairs. Six larger-offset seam cases bind. Its 75 N·m rating applies statically, and 7.112 kN local catch load has no qualified support. Preserve the L25 inspection-panel improvement separately. [Arm](arm.md) · [Head](neck.md).

## Baseline and accounting

| Frozen geometry | Bodies | Loaded estimate with 0.500 kg challenge | Interpretation |
|---|---:|---:|---|
| S46 full | 2,035 | 103.355 kg | 80 mm shoulder and L24 with G46 guards |
| Split | 2,063 | 103.619 kg | broad terminal reservations |
| S46-D | 2,077 | 103.593 kg | 16 EE47-D shapes replace two reservations |
| G46 90 mm against S46 full | 2,039 | 104.066 kg | 40 removed, 44 added |
| L25 panels against S46 full | 2,047 | 103.380 kg | 36 removed, 48 added |
| L25 yaw against panel reference | 2,024 | 101.979 kg | 44 removed, 21 added, 0.350 kg mount reserve would bring this to 102.329 kg |

The 104.305 kg S46-D and 90 mm estimate is a signed substitution with no corresponding supplied combined assembly. Only 51.778 kg of the original 103.355 kg maps to explicit IDs. This includes modeled assignments. The balance covers reserves, provisional propulsion and challenge mass. The 110 kg comparison is not a rating. The 6.080 kg L24 head grows by 0.058 kg with the G46 inspection panels. Its 128 g uncertain hub and 3.685 g rotor revision are already carried. S46-D first moments reproduce except for +0.0100 mm Z using the final ledger, consistent with 63 g pigtails moving 16.5 mm. Use 352.465 mm before resolving displaced hardware. The 24 g difference between EE47-D’s initial comparison and S46-D matters for traceability, not as a measured margin. L25 D-mass.csv also starts from that earlier comparison. See [mass replay](mass.txt).

Four stock price extensions reproduce $1,183.37. Eight items remain unpriced in this narrow subset. Other options, supports and prototype costs are outside that figure. No option is added to the procurement register.

## Scope

The [read-only remote check](branch.txt) matched all 578 blob identities, sizes and modes and 44 subtrees against the compact R49C proposal. Public main is the sole parent. This review changes no ref. [Reproduction and limits](REPLAY.md) · [input digests](inputs.csv). All evidence is digital. G47 and its matching electrical revision require their own frozen review and are excluded here.

