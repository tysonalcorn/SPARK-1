# Repeat the checks

From this study directory use `python3 -B report/check.py` with Python 3.11 or later and assertions enabled. No network, equipment or optional numerical packages are required. The runner verifies input hashes against [scope.csv](../scope.csv), calls 16 scripts with their study directories, then checks each result against the same-named text file. It checks the study calculations and assumptions. It cannot establish reliability or safe operation.

| Check | Independent calculation and limits |
|---|---|
| delta67 | Reconcile G64, G65 and L43 occurrence lists, the allowance and the missing parked-head mass change. Compare a 50% coil duty with release during each of the 111 moving minutes. |
| section67 | Recover peak force from drop energy and 2 mm linear travel, root bending and stud torque. Check the L44 contact shift using eccentric rectangular-section stress. Neither screen predicts local yielding or actual absorption. |
| arrest67 | Solve unilateral support using each candidate contact triangle. Intersect tangential force and moment limits by projection. Match 160 summaries and expose branch-dependent cases. Rigid contacts and single-axis grip only. |
| hold67 | Use roll and yaw equilibrium to split force by side. Clip each side’s admissible edge force polygon by friction, normal and torque limits. Intersect the summed pitch interval with demand and bisect required torque. Independently matches all 1,024 static edge rows. |
| edge67 | Bound static torque by summing two axles. If H is horizontal edge force, the pitch balance gives edge vertical force A + B H. The edge tangent sum is then α H + s A. Add α times flat tangent demand W g − H, where W is normal weight and g is grade. Divide the absolute sum by the number of edge brakes plus abs(α) times the flat brake count. Apply the study's 1.5 factor and 0.075 m tire radius. Ignore yaw, roll, grip and contact retention. Test all 1,024 source rows against this relaxed bound. |
| lip67 | Derive auxiliary radius, projected approach and rim height from component extents. Solve for onset while straddling a square edge. See the separate native replay below. |
| grip67 | Eliminate chassis heave from the elastic suspension equations. Bound the right-front secondary contribution by both side balances. The fixed spring case models sliding drag while moving. Static holds can develop less torque. |
| impact67 | Invert the submitted work proxy F(gap + stroke)/stroke. A comparison ceiling L greater than F requires at least F × gap / (L − F) of stroke. Check the remaining hard clearance. No landing capacity is inferred from catalog loads. |
| service67 | Count blocked approaches rather than individual interfering bodies. Compare initial and trimmed plates at matched loads. |
| stand67 | Reconstruct contact intervals for symmetric blade losses across 504 withdrawal positions per case. Keep the two modeled hosts separate. Check both centerline and adverse edge-only loading. |
| energy67 | Integrate each domain independently. Stop credit at first energy exhaustion. Check a Thevenin source against the protective voltage and current limits. Moving-only release power is a new sensitivity. |
| dispatch67 | Exhaustively split 24 contiguous rooms into whole outings. Retain floor changes, remote returns, repeated startup, review, export and the separate 2 Wh per-domain allowance. Budget the 30-minute hold on each outing but add it to the elapsed schedule once. No autonomous restoration. |
| catalog67 | Check expanded prices, first-piece vs four-unit stock, currency substitutions and installed vs removed hardware. Anchors from the [previous review](https://github.com/tysonalcorn/SPARK-1/tree/5f53a3ed797b4ce26b60f2b526f4927412297226/studies/r66) include S61 system/partial receiver totals, G63 receiver M8 split and L43 direct planning labor, tax and freight. |
| match67 | Reconcile the tandem mass changes, alternate L43 and L44 kits and S62 guarded captured-spindle calculations. Base G64 126.84626946 kg uses the parked L42 configuration per the previous mass64 table. |
| head67 | Check part allocations, pin load, lever limits, necessary lost motion, jaw indexing and service. The last ideal minimum-torque calculation deliberately retains the earlier 0.4° play scenario. |
| yaw67 | Integrate step-brake impulse, timing and work across L44 cases with the revised 1° allowance. Independently check release energy and repeat duty. |

## Additional native CAD witness

The frozen source archives in [sources.csv](../sources.csv) are identified for audit only. Their binary models are omitted here. With the exact S62 and G65 originals, extract them separately and pass the paths to the original output and result folders to `python3 -B report/lip67native.py S62_OUTPUT G65_RESULTS`. CadQuery 2.7 and Open CASCADE are required only for this check. The receipt [lip67native.txt](lip67native.txt) identifies each inner geometry archive and the separate trim replacement. The 20 base poses and four trimmed poses use rigid, flat slab solids. The main pitch sine is the signed vertical rise divided by 374 mm. The lower tire center is 55 mm from the high edge, leaving 23.25 mm of low floor between the primary contact and the gap. At 12.70 mm the nearest a 75 mm nominal primary could first touch the edge is 41.76 mm, so that primary still clears it. The model checks low bodies at the specified pose and records positive volumes over 0.00001 mm³, with no credit for physical deformation, measured axle spread or runtime control.

Run `python3 -B report/order67native.py S62_OUTPUT G65_RESULTS` using the same folders to check all six original occurrence lists against L43. This uses the Python standard library only. The result is in [order67native.txt](order67native.txt).

All unselected originals, replay environments, commercial drawings and source manuals are excluded. Item descriptions and source links are factual references only.

