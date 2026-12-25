# L8 head • S30 integration review

**Keep the head parked, independently supported and isolated.** This digital alternative preserves the central camera, moving LED eye, antenna and closed cheek. A removable tool catches the four cheek screws while the cosmetic badge is off. Only the tool changes. The installed head gains zero mass. No build, lift, service, motion, energized test or recording is authorized.

[Eight-page illustrated guide](SPARK-1-L8-Assembly.pdf) · [Named head STEP](native/L8-step.zip) · [Native solids](native/C7B.zip) · [Keeper](service/service.md) · [Interfaces](interfaces/README.md) · [Print checks](print/README.md) · [File origins](PROVENANCE.md)

| Installed head | Same camera with selected layers hidden |
|---|---|
| ![Ivory shell, dark neck, amber iris and three-bar cheek](review/head.png) | ![Exposure of the ocular carrier, mast, supports and lower mechanism](review/inside.png) |

Both images use the registered model and omit the clear glazing for visibility. Guide page 2 shows the robot against a 1.70 m reference at 1:8 on US Letter at 100%. Page 5 shows neutral, a +10° glance on both eye axes, and a closed shutter. These are optical targets. No actuator motion or optical performance has been demonstrated.

## What fits in the parked assembly

1. Start with the [S30 occurrence register](../../../../cad/parts.csv) and its [native assembly](../../../../cad/assembly.zip). Work in mm, with +X forward and +Z up. Keep the world origin. Select the 776 **revision L3** records across both modules, 664 in 07-head and 112 in 08-shell. Replacing only the head module leaves duplicate skin.
2. Keep all other 1,257 records including the 16 F3 neck parts and stationary audio. Append installed.brep in installed.txt order from C7B. Use the [member table](native/members.csv) for identity, nominal mass, frame and display colors. The resulting [2,058 positions](review/positions.csv) occupy X −257 to +348, Y −346.7 to +283, Z 0 to 1219.2. The lid reaches 1139.7, its hardware 1141.35 and the lens center 1054.7.
3. The [contact check](review/contacts.csv) screened 1,006,857 cross-boundary pairs. Native intersections for 118 bounding candidates showed none above 0.00001 mm³. This excludes joint internals, compliance, missing harnesses, wear and movement. Of the 801 head occurrences, 754 share an old ID with bounds and volume within 0.01 mm and 0.01 mm³. Use the complete set. The STEP reimport restored 801 labels and valid solids with maximum bound change below 0.000001 mm and maximum relative volume change 0.0221%. Use BREP for exact checks.

## Load path, tool access and motion

The L_base deck sits at Z875 to 883 on two F3 plates at X±62. The bearing faces of the plates span Z865 to 875. The pilots enter to Z879.5. At Y−136 and +138 the Ø10.6 lands have nominal radial play 0.65 on the negative-X side and 0.95 opposite. The elongated pocket at (−62, +138) adds 0.80 in each Y direction. These dimensions describe assembly play. Establish positive shear transfer and measured stiffness separately.

| [Eight seat checks](review/mount.csv) | M8 × 18 primary | M5 × 16 backup |
|---|---:|---:|
| X, same two Y stations per side | ±62 | ±49 |
| Plain shank overlap with nominal tap zone | 10 mm | 8 mm |
| Gross coarse pitches before chamfers and runout | 8 | 10 |
| Tip inset from plate underside | **0 mm** | 2 mm |
| Vertical approach gauge, length 80 mm | Ø6 | Ø5 |
| Guards obstructing a straight approach | 4 of 4 | 4 of 4 |

The [mount screen](mount.py) uses round gauge shafts from 0.05 mm above each cap. Only the corresponding G2 quadrant intersects each shaft. A hypothetical extension **1 mm beyond the plate** hits four C30 posts at M8 and two at M5. The M8 case has no nominal allowance for excess length. Before closure, require measured usable full threads, head bearing, tip clearance, tool and hand access, torque reaction and secondary retention under any single fastener loss. No thread helix, allowable torque or safe shortening follows from these gauge lengths. Guard removal and neck access require a separately engineered workshop fixture.

Keep all B2 stays and pitch locks intact. The [restraint check](review/restraint.csv) found 101.06 mm³ interference between one upper and lower stay on a hypothetical +0.25° yaw. An independent +0.25° pitch about the Y axis through X37 Z954 puts 1.86 mm³ of the lug into its lock. Continuous yaw remains a design goal. A bearing and rotary data channel cannot resolve these mechanical conflicts.

The [external screen](review/arm.csv) bounds all yaw angles around world Z for 698 P/R members against the 130 **parked** arm members. A radius bound and a vertical interval expand for hypothetical pitch. The minimum lower bound falls from 12.153 mm at neutral to 9.209, 6.221, 3.189 and 0.115 at ±1°, ±2°, ±3° and ±4°. At ±5° the bound is inconclusive. A [single upper stay against one shoulder web](review/shoulder.csv) gives 34.433 mm at its closest sampled point, 38.5°. Neither study qualifies a moving arm or a complete mechanism. Require redundant mechanical arrest, limited forces, probe and hair exclusion at all seams, fault recovery without power, load and deflection proof, and a new combined sweep before reconsidering motion.

## Module checklist and handoff

| Subsystem | Candidate evidence | Hold before review advances |
|---|---|---|
| Cheek | C701–705 and B063 keep the 2 mm blind floor. The [external keeper](service/service.md) captures the four M2 heads at 1.60 ±0.05 mm lift. Nominal gross overlap 1.40 mm, modeled worst usable 0.55 mm against a 0.40 target. | 482 rigid comparisons matched, including 76 expected blocks. The 1,024-corner stack allows just 0.05 mm additional loaded shift. A 0.80 mm total thread loss fails. Require a representative thread section, captured tools, independent holder, fragment catch and loaded deflection proof. No camera access through the badge. |
| Eye and privacy | B013–035, B044–061, gaze journals, two FS0403-FB and four bushings. Central UB0234, 56 LEDs, opal diffuser, septum, opaque disc and independent indicators. | [Ray and shutter study](interfaces/README.md) found 22 of 153 rays clipped at 5 mm pupil inset. Require actual entrance pupil, corner chart, banding, flare, opacity, hard isolation, interlock, strain relief and calibrated pose timing. Eye and camera remain workshop-only. |
| Mast | B007–012 and B093–104, flexible tip, dual-axis kit, Pico, touch and 24 pixels. | Verify kit availability, pivot stops, braid, flex fatigue, pull-off containment, insulation, inadvertent touch, pinch and thermal faults. Keep drive and roof captured in the workshop. |
| Yaw, pitch and supply | B001–006, B036–043, [open components and routes](bom/gaps.csv). EM022-24GV uses a dedicated Gigabit channel and **one** supply and return pair. Leave six other contacts isolated. | Require DC derating, cable exits and life, actual branch protection, independent arrest, output encoder and stop on lost link. The 20 V sensitivity reaches 5.089 A on lost limits. Two 5 V converter gauges leave the 12 V pitch supply unresolved. |
| Body audio and sensors | [Body ledger](bom/body-audio.csv), four stationary microphones, playback reference, guarded speaker, manual mute and lamp. Keep IO14_D455 and IO14_C1 separate. | 36 microphone paths were clear. 82 of 197 speaker samples hit the guard. Four poles alone cannot isolate supply, two clocks and two data lanes. Prove hard mute and back-feed protection, then azimuth, playback rejection and sensor coverage separately with consent. |
| Inspection plates | [Ten oriented STL objects](print/README.md) for a nominal 256 mm cube. Preserve the original installed mass allowances. | Keep the 19 S30 comparison rows separate. Check the visor mesh discrepancy, insert pilots, supports, ports and film thickness. No machine code or production slicing approval. |

The [installed ledger](bom/C7B-installed.csv) assigns all 801 occurrences exactly once to 236 groups. This includes 274 hardware pieces across 66 groups. [129 board references](bom/placements.csv) are already counted. The body, external fixture, 16 unresolved items and 15 candidate routes are separate. Eye and mast subset counts overlap the installed ledger. Prices are incomplete for 205 groups. Do not sum mixed currencies, donor allocations and kit prices into a purchase total.

The ledger gives 4,480.023 g plus a **planning allowance** of 489 g, or 4,969.023 g. The 630 pitch members account for 2,262.659 g with bare modeled center at (31.333, −4.447, 1031.594) mm. Their 169 g allowance is included in 489 g. That leaves just **18.341 g** to a provisional 2,450 g pitch limit. Neither allowance is a measured harness mass or safety factor. Weigh the complete, wired and guarded assembly and verify balance under loss of torque. The 97.994 g keeper is independent workshop tooling and has no lifting rating.

## Reproduce offline

Use a scratch copy of the repository. From this directory the first two commands check the supplied records without a CAD kernel. The remaining commands use Python 3.12, CadQuery 2.7.0, cadquery-ocp 7.8.1.1.post1, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, ReportLab 4.4.10, pypdf 6.21.4 and g++ with C++17. Use a fresh writable output directory outside the tracked tree. Keep assertions enabled.

```sh
sha256sum -c SHA256SUMS
python3 -B audit.py
export OPENBLAS_NUM_THREADS=1
out="$(mktemp -d)"
python3 -Bu review.py "$out" --brep
python3 -Bu mount.py "$out"
python3 -Bu sweep.py "$out"
for table in positions contacts mount arm restraint shoulder
do
    cmp "review/$table.csv" "$out/$table.csv" || exit 1
done
python3 -Bu exchange.py native/L8-step.zip
python3 -Bu exchange.py "$out/L8-step.zip" --create
(cd print && python3 -Bu build.py && python3 -Bu s30.py)
python3 -Bu mesh.py "$out"
python3 -Bu illustrate.py "$out" "$out/art"
python3 -B guide.py "$out/art" "$out/SPARK-1-L8-Assembly.pdf"
```

The optional [tool replay](service/service.md) and [electrical and ray replay](interfaces/README.md) overwrite generated evidence in their respective folders. Run those in separate scratch copies. Compare numerical results where translators or kernel versions change serialization. No tool here controls hardware.
