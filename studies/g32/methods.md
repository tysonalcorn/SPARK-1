# Mechanical evidence and replay

[Return to the assembly review](README.md)

## Reproduce

Use the same environment as the [parked model checks](../../validation/README.md), with Python 3.12, CadQuery 2.7.0, NumPy 2.3.5 and SciPy 1.17.0. Only the illustration also needs Pillow and locally available DejaVu Sans regular and bold fonts. From the project root, choose a fresh output directory.

```sh
python -B tools/check.py
python -B tools/loads.py
python -B studies/g32/build.py check-g32
python -B studies/g32/drawing.py check-g32/assembly.png
```

The builder pins the two input files, reads the 2,033 original occurrences in register order and checks proposed solids against the resulting 2,041-body model. It checks positive intersection volume above 0.00001 mm³ after bounding-box screening. Contact is allowed. It reimports STEP and BREP, requiring valid solids, identical order, bounds within 0.002 mm and volumes within 0.01 mm³. Compare fresh CSVs to [results](results/). Geometry transfer order and numerical values matter more than serialization. The fixed STEP header date is a reproducibility placeholder.

## Access

Each [row](results/access.csv) starts at the outward head face. Columns report a straight 100 mm bit stem, a cylinder sweeping the head diameter outward by the full screw length plus 2 mm, then the additional bit envelope when following that withdrawal. The shank remains inside the original trace until it enters this swept space. A 100 mm stem is an inspection choice. Neither engagement with a recess nor clearance for hands, a grip or a wrench follows from a clear cylinder.

| Group | Screws | Stem blocked | Head blocked | Extended stem blocked | Unique blocked | Remaining after listed exclusions |
|---|---:|---:|---:|---:|---:|---:|
| Arm | 76 | 49 | 48 | 0 | 55 | 0 |
| Alternative tie | 4 | 0 | 0 | 0 | 0 | 0 |
| Tray | 34 | 15 | 11 | 5 | 15 | 3 |
| Wheel | 16 | 8 | 0 | 8 | 8 | 0 |

The columns overlap. [Access dependencies](access.py) exclude selected later parts for each probe independently. They are not permission to remove installed components. Three residual tray conflicts require the detached groups below. [Arm witnesses](results/arm.csv) move the actual screw geometry to one conflicting pose per case. The smallest demonstrated collision is 0.415 mm³. The root and hand contact records refer to the unchanged parked assembly.

## Shoulder alternative

[Source](tie.py) · [Mass and geometry](results/interfaces.csv) · [Demand sensitivity](results/joint.csv)

Two 6 mm webs retain their original outside faces. Each gains an integral 12 × 20 × 60 mm local foot including 6 mm of existing material. A replacement 6 mm tie has four Ø5.5 holes. Stations lie at X −35.6 and 10.4, Z 777 and 817. Each modeled M5 × 16 screw has an Ø8.5 × 5 head and 4 mm hex recess. Its 1 mm washer has Ø10 outside and Ø5.3 inside. The 13 mm blind envelope receives 9 mm nominal penetration, leaving 4 mm geometrically. Threads, drill points, radii, usable depth, seating, torque and clamp retention remain unspecified. The 12 mm foot requires a different blank. No unsupported glued-on rib is assumed.

The arm free-drop study uses imposed gravitational moments of 6, 9.95 and 10.277 N·m. Holding the moment constant, the average resisting moment equals the moment times the total descending angle divided by the stopping angle. Five degrees of drop followed by one degree of stopping gives 61.662 N·m in the highest case. Multiplying by 1.5 yields **92.493 N·m**. Impact peaks can be higher. There is no installed arrest mechanism credited.

For a separate pure overturning couple across 40 mm, the row tension is 2,312 N. Two ideal stations would take 1,156 N each. If one takes all, the modeled head annulus sees 66.67 MPa average pressure. For pure torsion about the tie normal the ideal four-point group gives 759 N shear per station. These separate sensitivities omit lever-arm forces, joint slip, local bending, thread stripping, fatigue, uneven seating and the upstream rail connection. They do not establish allowable torque or door force.

The two webs, tie and eight fastener bodies add 54.04 g. The sleeves and rings remove 11.43 g. Net **+42.61 g** assumes 2.70 g/cm³ for the machined structural pieces and 7.85 g/cm³ for the fasteners and rings. This is a volume comparison. It excludes secondary retention and tooling.

## Tray fit and transfer

[Source](tray.py) · [112 fit cases](results/tray.csv) · [Transfer calculation](transfer.py) · [32 records](results/transfer.csv)

- Four 82 mm sleeves retain Ø10 bores. OD changes from 16.8 to 16.4 mm. The Ø16.84 yoke bores then have 0.220 mm radial clearance, up from 0.020 mm. At radius 57 mm, mismatch is 114 × sin(roll/2) mm. The original interferes at 0.021°, the alternative clears 0.20° by just 0.021033 mm and fails at 0.25°. Even at 0.10° only 0.120516 mm remains for combined errors. Compare the nominal annulus area and second moment using the difference of squared and fourth-power diameters respectively. Area drops 7.29% and bending stiffness drops 10.51% for the same alloy.
- Four 2 mm rings change from Ø13/5.9 to Ø11/5.6. The cover pocket radius remains 6.8 mm. Original relative offset of 0.40 mm produces 1.270 mm³ overlap. The smaller ring clears 1.15 mm with 0.15 mm remaining but interferes at 1.35 mm. These are imposed ring-to-pocket offsets, not allowable bolt motions. Ring annulus area drops 33.2%. The single M4 cover screw does not control clocking. Verify bearing, cover rotation, retention and real washer tolerances before adoption.
- The detached tool check moves the upper group 40 mm above the lower group, both 200 mm forward. It checks the four tie screws after alignment. Vertical descent is bounded against the lower group by swept boxes. The joined group then translates along X. For the 200 mm approach, 63,964 moving-to-fixed box comparisons bound the path continuously, with 2.32 mm minimum separation at the hatch. Four additional coaxial sleeve contacts are tested separately over X154–172 with radius 8.419 and 8.421 mm go/no-go cylinders. The 2.32 mm value excludes these contacts. All intentional motion here is rigid and parallel. Sleeve support, fixture entry, wiring, real angular errors, nut loading and capture remain unresolved.

## Wheel constraints

[Source](wheel.py) · [232 measurements](results/wheel.csv) · [Parked proof screen](../../docs/evidence.md)

The G30 carrier and K29 rail are baseline-only comparisons. The M6 envelope has 11.75 mm overlap and 3 mm tip reserve. M8 × 20 spans 8 mm of carrier and 12 mm of blind receiver. There is no reserve for bottoming, debris, incomplete threads or dimensional error. Neither the gauge cylinders nor this comparison specify a replacement screw.

Moving each carrier half toward the wheel axis along X gives pilot contact at 0.10 mm, 3.857 mm³ interference per half at 0.12 mm and 10.165 mm³ at 0.14 mm. At 0.14 mm the split still has 0.020 mm clear and the rails and modeled screws remain clear. A replacement design must independently establish pilot location, fit and clamping. Each caster stem and tool gauge remains 10 and 3 mm respectively from its cartridge. No bearing, support or brake rating follows.

## Provenance

Original SPARK-1 study under the project [MIT license](../../LICENSE). The geometry inputs are the public [assembly](../../cad/assembly.zip) and [register](../../cad/parts.csv). The plate is a fresh orthographic projection of those project solids and the proposed interfaces. Product-shaped volumes are simplified fit gauges. No manufacturer files, font data, machining instructions or hardware control are supplied. [Third-party notices](../../THIRD_PARTY_NOTICES.md) apply.
