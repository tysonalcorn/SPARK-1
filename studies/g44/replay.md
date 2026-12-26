# Review and replay

This study is original SPARK-1 work under the project's MIT license. It contains comparative solid gauges and engineering data. Supplier manuals, geometry, linked documents, trade names and ratings remain with their owners. No supplier CAD, reference renders, third-party software source or motor control code is distributed here. No BOM, main branch or release is changed. Prices are separate listing references, excluding freight, tax and tooling. The [28-row delta](delta.csv) keeps fixture, mutually exclusive options and all open items outside any procurement sum.

## Source identity

Use the exact original sibling artifacts with local names and SHA-256 in [core.py](core.py), [combine.py](combine.py) and [crown.py](crown.py). Keep inputs separate from the output directory. The six pinned early references are G43, EE43, L21, the S43/L21 addendum, panel43.csv and panel43.zip. Supply S44-body.zip for the 1,975-member intermediate and SPARK-1-L22-review.zip for the 1,964-member L22/S44 joint study. The final G44 view projects the L22 joint, 132 separated finish zones, split tray and revised mechanical elements. Its old running gear is suppressed. No physical motor attachment is shown. The S09 one-arm view, S04 and original utility-arm concept were visual references only.

The L22 joint keeps the artwork, optics and guard geometry of the head study. Replacing the old elbow group adds 12 members and fitting the cuff while retiring the old palm and fingers keeps the post-update count at 1,976 before separate hand, cheek, new wheels and carrier. [Crown replay](results/upper.csv) compares all 710 upper items against arm geometry in 60 discrete poses. Disjoint bounding boxes alone reject the candidates. A zero count in the narrow column gives no measured clearance, yaw, cable or continuous path guarantee. The output front cover still shows the tall neck, exposed lead loop and pod/hand openings. Do not conceal mechanical holds with styling.

## Run locally

Tested with Python 3.12, CadQuery 2.7, NumPy, Pillow, DejaVu Sans and g++ with C++17. Use a separate empty output directory. Commands assume a POSIX shell with absolute values assigned to INPUT and OUTPUT. Archive member digests take precedence over names. Run only the original reviewed L22 package because the projection compiles its project-owned raster.cpp in a temporary directory.

```sh
set -eu
for study in elbow kin deck action pod specimen limits combine dock cheek refined balance crown integrated route compat plate verify
do
    python3 -B "$study.py" "$INPUT" "$OUTPUT"
done
```

The manifest freezes delivered bytes. Geometry exchange headers, tessellation, face order and tiny Boolean residues can differ between CAD kernels. Inspect [reimport](results/reimport.csv) for 19 STEP/BREP pairs and 291 solid occurrences including repeated witnesses. The solid count is never a purchase count. The validator reopens both formats, checks count and validity and compares absolute volumes against the paired CSV with tolerance max(1 mm³, 0.001%). This detects file damage and large mismatches. It does not establish load ratings or fit on hardware.

## Version map

1. [elbow.py](elbow.py), [kin.py](kin.py), [action.py](action.py), [limits.py](limits.py) retain early failures on the exact L21 body. The first 8,046 joint cases compare motor and link substitutions. Original same-link pairs and known compound joint interfaces in the moving broad test are skipped. Static elbow seating is separate. [pod.py](pod.py), [deck.py](deck.py) record the first space and reaction grids.
2. [combine.py](combine.py) uses S44-body and retains a failed raised handle as revised_usb0 and revised_usb6. [dock.py](dock.py) supersedes it with dock_0 and dock_12. Those are separate task subsets. External mock fixtures are simple geometry. Do not treat an axis or slide as hardware. [cheek.py](cheek.py) supersedes the simple standoff. Its checks address the guard on selected trajectories. No single witness STEP contains an entirely assembled car.
3. [refined.py](refined.py) controls joint demand. [balance.py](balance.py) provides the moving point ledger for [integrated.py](integrated.py). Only integrated_mass incorporates L22 + 500 g, S44 growth and G44 together. [route.py](route.py) is the corresponding force sweep. A sample under the trigger values is an arithmetic result only.
4. [compat.py](compat.py) cross-checks the intermediate S44 input against L21 plus the original L22 S44 retirement/replacement list. The two older [preview cowls](results/input_comparison.csv) differ by 0.8 mm in X and 1,978.50/2,374.72 mm³. Use the R47-relieved pair in joint.zip. The [corrected comparison](results/input_corrected.csv) checks every intermediate member by identity, volume and bounds. No prior cowl is used for the final views or clearance. The mid cover is already carried at 439.093 g in the S44 module ledger, agreeing with s44-final.csv. Do not add the 5.53 g correction again. [plate.py](plate.py) is a drawing generated directly from CAD in a static posture. All other picture references are excluded. [specimen.py](specimen.py) is the independent blank-only workshop geometry.
5. [verify.py](verify.py) gates digital integrity and checks that important negative results remain. All CSV release fields are zero. Quarantined alternatives, materials, safety needs and subcomponents must be reviewed by the lead before any BOM or public change.
