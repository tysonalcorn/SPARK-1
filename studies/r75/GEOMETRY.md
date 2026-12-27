# R75 local models and verification

**Diagnostic models only. All fabrication, handling, electrical connection and operation remain on hold.** The files use millimetres, with X forward, Y lateral and Z up in the body views. No machine instructions are supplied. Each view has a distinct scope. Adding the counts would double-count many components.

| Loose geometry | Occurrences | How to read the model |
|---|---:|---|
| [G74 installed wheel subset](G74/studies/g74/results/installed.brep) | 374 | Local four-station baseline with six frame ties at each station. [Order](G74/studies/g74/results/installed.csv) |
| [G75 priced subset](G75/studies/g75/out/reference.step) | 60 | Already in G74. [Order](G75/studies/g75/out/reference.csv) |
| [G75 stock-root challenge](G75/studies/g75/out/root_study.step) | 4 | Rejected stock comparison in place of the reference angles |
| [S70 D70 side bay](S70/studies/s70/exchange/D70.step) | 24 | Sixteen guide and fastener shapes, eight early connector and lead gauges |
| [EE75 link](EE75/hardware/electrical/ee75/link.step) | 4 | Alternative to the original J port, mate and tail. The original jacket remains a routing gauge |
| [EE75 service](EE75/hardware/electrical/ee75/service.step) and [USB tools](EE75/hardware/electrical/ee75/usbtool.step) | 4 and 3 | Tool envelopes, excluded from installed mass |
| [EE75 cable storage](EE75/hardware/electrical/ee75/stow.step) | 5 | Two open combs with a 1 m coil and two caps. Local test with no host wall or lid |
| [L52 face](L52/studies/l52/optics52.brep) | 228 | [Part order and volume](L52/studies/l52/step52.csv). Subset of a 577-occurrence upper, with all 14 pivot changes already included |
| [L52 low control bay](L52/studies/l52/low52.step) | 42 | [Order](L52/studies/l52/low52.csv). Reuses 16 D70 shapes and substitutes 26 for all eight earlier proxies. Select one bay view at a time |
| [L52 offset gauges](L52/studies/l52/offset52.step) | 5 | Jaw and key sensitivity only. No positive actuator or withdrawal proof |

## Replay offline

From this directory run the first command for standard-library arithmetic. The second includes the static load solver and native CAD checks.

```sh
python3 -B report/check.py
OPENBLAS_NUM_THREADS=1 python3 -B report/check.py --loads --native
```

Use assertions enabled. The recorded environment used Python 3.12, CadQuery 2.7.0, cadquery-ocp 7.8.1.1.post1, NumPy 2.3.5 and SciPy 1.17.0. Replays read local files only, compare exact expected text and verify every input in [scope.csv](scope.csv). See [sources.csv](sources.csv) for archive digests. No upstream archive, supplier file, Internet connection, controller, printer or robot is needed. Kernel and solver versions can affect borderline distances. Keep mismatches visible.

## What each check can support

* [Root](report/root75.txt), [passage](report/passage75.txt) and [loads](report/load75.txt) use local solids, analytic test leads and an independent linear program plus equal-stiffness pad model. The catalog 9.525 mm root overlaps all four housings by 0.704 mm³ each. The 6.35 mm study clears those pairs with unknown residual strength. With the modeled covers, keeper and flange bolts absent, the wheel path includes a 6.5 mm outward offset and 82 mm drop. A 1 mm drop at 4.4 mm offset overlaps the pilots by 1.047 mm³. Opposed plug errors of 1.5 mm consume the nominal gap. Sample clearance omits full cable deformation and any carriage.
* [Stack](report/stack75.txt), [tube](report/tube75.txt) and [panel](report/panel75.txt) separate tool access from fastener engagement. All 24 top openings correspond to underside obstructions after the drives are seated. The depth screen exceeds 11 mm in 432 of 648 stacks. Two nearest sleeve crossings per rail have only 0.5 mm clearance. If errors apply on each of two axes, one apparently positive 0.00489 mm allowance becomes −0.01582 mm. Local section modulus falls 10.41%. A revised captive-screw alternative loses its robust travel window with ±0.10 mm stack variations.
* [Dock](report/dock75.txt) and [helix](report/helix75.txt) check EE75. A centered stepped release tool alone cannot prove a pull. The cable model allows a rigid 125 mm lateral exit without positive capture. The 5.5 mm jacket at 2 mm axial error has only 0.069 mm calculated reserve. A 6 mm jacket fails that comparison.
* [Bay](report/bay75.txt) and [key](report/key75.txt) check the distinct L52 variant. The low bay has 204 locally clear exit samples. The full-host [access table](L52/studies/l52/access52.csv) reports 33/51 hits at 8.75 mm, 25/25 if the key remains in place, and 20/50 under 0.5 mm release-tool error. The six lower drivers and five sockets have no late access. Grip-to-guide clearance does not establish plug-to-mate alignment.
* [Native eye](report/eye75.txt) and [sampled optics](report/optics75.txt) distinguish journal contact from iris, pupil and shutter coverage. At the quoted selection and drift, use the calculated azimuth residual 0.00647 mm. The outer span is 92 mm. With a per-axis 0.008 mm error, elevation margin falls to 0.00150 mm. Inspection uncertainty, loaded drift and wear could consume the residual.
* [Link assumptions](report/linkbudget75.txt) distinguish the L52 inherited loop cases from EE75 wire and contact losses. Two 40 mΩ contacts and the EE75 wire alone require 146.62 mΩ at 20 °C, exceeding the 120 mΩ sensitivity. At 2 m even the best USB case gives 4.7218 V against a provisional 4.75 V floor. Five slice rows are reported estimates. One face orientation, the crown and two coupons total 54.71 g in the face-up case. No print program or material increment is included.
* [Mass](report/mass75.txt), [shop](report/shop75.txt), [vehicle lots](report/lots75.txt), [electrical lots](report/lines75.txt) and [head swap](report/cost52audit.txt) reconcile overlapping scope. [Logic](report/logic75.txt) and [power](report/power75.txt) check numerical assumptions. Host-only evidence, supply protection, reset timing, independent witness circuits, pack isolation, fault handling and full mission duration all need separate validation.

No fitted product rating follows from an analytic commercial envelope. There is no approved lift, assembly sequence, energized trial or user service procedure.

