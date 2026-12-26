# Replay and provenance

All geometry is from original SPARK-1 project studies or new parametric primitives. The component and wire reservations are independent dimensional approximations. Catalog links are evidence only. No vendor model, footprint, image or manual is bundled. This local snapshot requires independent review. It does not modify the project baseline.

## Input snapshots

The included manifest delivered beside the archive identifies every exact member. S43 and G43 were in concurrent development. The studies use the following exact files, without assuming that any later peer package is identical.

| Source | Bundled files | Boundary |
|---|---|---|
| L20 review ZIP with SHA-256 0de991e3a5cac46e53a57416b94554a4f6b4e0521c21e22ebd2f90ce52ba5878 | L20.csv from all-mass.csv | Upper mass and role lookup, original 730 installed rows after bench exclusions |
| S43 coexistence.zip with SHA-256 3378bc70aa1da091f1c1e619aee4612b1e89199b08276edbf928eeb331bd34b5 | S43.zip, S43.csv from spine-index.csv | 1,965 solids, including 716 L20 occurrences, two longitudinal rails and 1,247 body occurrences |
| S43 paired comparison | paired.csv from paired-index.csv, upper.csv, palette.csv | Alternative bridge geometry volumes, post mass and project colors. Paired geometry is excluded from L21. |
| G43 working results | installed.csv, installed_balance.csv, budget.csv, G43.csv from locations.csv | Five installed groups, 16 balance cases, 20 mass cases, negative mobile platform fit screens |
| R46 trade ZIP with SHA-256 86865a1c56de8f96034d85bc94e3365fac0d0888d62898b3a07dd224ae390d05 | trade.csv from ledger.csv | Conditional Hermes mass and moment substitution only |
| Original L8 project archive with SHA-256 12327524ec037fc677982cfba73683a7c397f681a01a1be13060a689c7365962 | raster.cpp and colors.csv | Project triangle renderer, selected identifier and sRGB fields |

## Local rebuild

Use a separate working copy. Python with CadQuery 2.7, NumPy, Pillow, a C++17 compiler and DejaVu Sans on Linux are needed for all views. No external model download, robot software or device access is required. Commands overwrite derived files in the selected working copy.

~~~sh
python3 -B mechanism.py
python3 -B access.py
python3 -B rotary.py
python3 -B desk.py
python3 -B sweep.py
python3 -B loads.py
python3 -B delta.py
python3 -B view.py
python3 -B body.py
python3 -B verify.py
~~~

To check the shipped model without regenerating, run only verify.py. BREP readers pair order.txt with the solids of assembly.brep in each model ZIP. The source geometry is in S43.zip. The independent mechanical results are head.zip, integration.zip and desk.zip. The three STEP files cover changed parts, wire gauges and the tabletop adapter hardware. Solid order is given in the same-stem text files. STEP and BREP reimport checked 67 solids within 0.003 mm³ by adaptive volume. Compare the records and geometry on regeneration. ZIP dates and STEP metadata may differ.

The scripts generate lower tool corridors, true-volume clashes above 0.00001 mm³ after bounding-box culling, rigid rotational limits, motor sizing inputs and load calculations. Zero witnesses are nominal. Tangent contact and sub-threshold overlap are possible. The LED and exterior colors are display properties only. Thermal behavior, load ratings of fabricated parts, installed wiring, operation and assembly safety have no physical validation.
