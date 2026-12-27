# G60 arm and tray joints • independent R63 screen

**Hold the load path.** The six M4 pan retainers, four M5×30 beam ties and four M5×20 root screws do different jobs. In the reviewed tray table the 10 mm pitch check is labeled M4. In the geometry that pitch belongs to the M5 roots. The beam centerlines are 45 mm apart, at Y −169 and −124 mm. The 86 mm dimension used in the shear estimate cannot be credited as the spacing of those beams.

## Tray and yoke

The replay carries the same factored 130.2 g pan and payload through stringers at X 204 and 330 mm, then across the two beam lines. This is one admissible discrete-support model without moment transfer at the ties. Reaction fractions are linear along each span, including signed overhang reactions. The script checks vertical force and both first moments.

* The 500 g pickup position already requires 17.50 N of inboard hold-down. The far-corner stress case requires 28.61 N net on the inboard line, including 31.33 N at its front tie.
* About the X 177 mm yoke face, the far-corner beam moments are +6.15 and −4.72 N·m. Dividing each by the 10 mm pitch gives opposing 615 and 472 N couple forces. The table’s 75.21 N equal-share estimate misses that load path. These forces depend on connection stiffness and bearing contact. They are neither measured bolt tensions nor a strength verdict. Structural self-weight, joint opening and prying remain out of scope.

Require a positive hold-down through the metal stringers, beams, yoke and frame. Check the actual bearing toe and thread engagement independently at each end. Resolve one loose tie and local flex before assigning payload. Support the unloaded pan and frame independently for service. The cosmetic apron cannot substitute for a tie.

## Shoulder and post alignment

* The 16 shoulder fasteners lie on a 31 mm radius. If only three adjacent shanks bear after slip, taking moments about their centroid gives a minimum peak shear of 1,204 N at 34.94 N·m even with the 150 N direct force favorably oriented. The evenly distributed three-fastener proxy gives 426 N. Specify a positive torque register or qualify the actual preload, friction and surviving pattern. The full half-proof friction comparison at μ 0.20 supplies 144.70 N·m at the bolt circle, below the separate 194.89 N·m gravity-arrest screen if that load returns through this joint. No credit for independent arrest without its reaction path.
* The 7.75 mm sleeve in the assumed 8.15 mm bore has 0.20 mm radial room. At 30 mm pitch, centering one end leaves only about 0.38° of in-plane skew. Equal 0.12 mm offsets in X and Z leave 0.030 mm. Equal 0.15 mm offsets interfere at all eight modeled pins. Require a common datum and two-hole gauge on a supported metal coupon. Check the full sleeve stack, edge bearing and free insertion before covers. Never force alignment with screw preload.

Run `python3 -B frame63.py <G60 results directory>`. Inputs are `armhost.csv`, `tray_tie.csv`, `joint_task.csv`, `output_group.csv` and `pin_fit.csv`. The replay uses exported bounds and offset comparisons. No fabrication, powered test or operational approval.
