# S47 head interface · parked CAD only

**Carry the four stationary L25 inspection panels. Retain the G47 yaw cartridge as an immobilized fit reference.** No motion, service, handling, purchase, print or fabrication release. The amber optical face, crown, mast and tapered outer contour do not change. Overall height remains 1,219.2 mm at the mast. The changes support a future service method using two positively engaged pickup shoes per panel.

## Scope and accounting

Use the G47 parked assembly including the nose. The 2,138 source bodies include all 702 head and collar IDs from the S46 ledger. The original L24 yaw cartridge still includes the TBM2G09413A motor, brake body and provisional 128.153 g hub. None of the 21 alternative L25 drive items is present. Keep all 44 original core IDs. Never transfer the 80H comparison's mass reduction, aperture, thermal, power, guard or arrest assumptions.

Remove exactly 36 IDs from [delta.csv](delta.csv), then append the 48 original project solids in [stationary.zip](stationary.zip), in order.txt order, yielding 2,150 bodies before other S47 changes. The 28 Q-series items and eight upper M4 screws retire together. Keep the lower plinths, four posts and lower fasteners. No shoes, driver gauges, external restraints or comparison mounts are onboard. There is no change to the public assembly.

| Item | Count | Disposition |
|---|---:|---|
| Upper PETG sectors | 4 | One of each L0_panel through L3_panel, navy finish |
| Twin-boss 6061 backers | 8 | Machined, thread and pullout data open |
| M3 × 10 button screws | 16 | Two per backer, 2 mm hex |
| M4 × 16 and steel stepped sleeves | 8 pairs | 3 mm hex. Underhead relief and sleeve retention open |
| Post compression pads | 4 | Selected thickness and bond required. No structural load |
| External shoes and shoe screws | 2 and 4 at once | Detached tooling only. No support rating or vehicle mass credit |

The digital mass substitution removes 327.456 g and adds 351.858 g. Apply **+24.402 g** once at Z923.8275 mm. The head ledger is 6.162586 kg including shared bolts. The G47 parked example becomes 106.682424 kg at XYZ (9.490, −15.085, 351.326) mm before any other S47 edits. [Other moments](conditional-mass.csv) use that same input. Do not add the hub, source reserves, or a cartridge seat a second time. These are planning masses. There is no physical weighing or released payload rating.

Use the L25 orders P01–P06 only as replacements. Its single M4 box reference is $36.74 for an inferred 100, conditional on actual hardware fit and available stock. No full cost. The four existing frozen L25 oriented STL hashes match plates.csv. Offline Creator 5 Pro estimates total 190.55 g including supports and brim, 25,028 s. Use those plates in place of the previous quadrants. No machine files are supplied here. Keep solid PETG mass for planning. Confirm support removal, seam and bore tolerances, thermal drift and layer strength with independently authorized coupons.

## Digital sequence and holds

1. In the isolated CAD build complete early lower anchor and plinth inspection before the shoulder and ledges. Lower M5 tool restrictions remain. Independent crown restraint and support of the robot must bypass any component under review. No support foundation has been qualified.
2. The rear backers and their two M3 retainers per station precede insertion. For one quadrant at a time, the paired external pickup shoes would need guides, independently supported reactions and a loose-parts catcher. No hands or complete carriage are modeled. Verify both pickup thread stacks before any load transfer.
3. With the supports represented, model withdrawal of both central M4 screws and both loose sleeves. The 4.4 mm bore clears the straight 4 mm shank radially by 0.2 mm. A 4.7 mm transition could instead intrude by 0.15 mm radially. A conservative straight 0.5 mm long cylinder represents a 1.0721 mm³ witness per sleeve. This is a challenge gauge, not a measured fillet. Require measured maximum transition and supplier limits, positive sleeve capture and qualified relief, shoulder seating and thread depths. [Radial budget](local-gap.csv) excludes temperature and warpage.
4. The outer quadrant, backers and shoes translate together toward +X on the right and −X on the left through 390 mm in the service model. Keep pads on the posts. The original L25 study recorded 80 clear near-seat rigid trials and six binds in 32 larger offsets. A ±0.45 mm drift can overload the foam even when rigid parts clear. Restrict future fixture design to ±0.10 mm guidance pending tests of pressure, crush, creep, thermal opening, debris, removal and return under an independently qualified support. Keep fitting and physical work on hold.
5. The retained brake offers 4 N·m conditional static hold against 4.24 and 19.77 N·m shock cases. There is no independent axial arrest, controlled fault stop, verified pitch restraint, protected wiring or qualified continuous rotary link. The retained guard has a 1.6 mm probe failure witness at +0.61 mm. The tighter hem belongs to the excluded drive. Require independent capture, measured stop energy, probe and tool tests, scale and reaction checks, and fault containment before any future review of motion or service.

## Reproduction

Use Python 3, CadQuery 2.7 on Linux, G47 results and the extracted L25 review with its original ZIP. [Input digests](inputs.csv) and [trace](trace.csv) identify the exact publications used for comparison. Run from this folder with separate inputs and a clean output folder.

    python3 -B check.py G47_RESULTS L25_FILES OUTPUT
    python3 -B reconcile.py G47_RESULTS L25_ARCHIVE.zip OUTPUT
    python3 -B corridor.py G47_RESULTS L25_ARCHIVE.zip OUTPUT
    python3 -B transfer.py G47_RESULTS L25_FILES OUTPUT

The [corridor test](driver-margins.csv) minimizes exact point-to-box distance along each driver section, subtracts section radius and a 0.001 mm rounding budget. It checks 24 drivers in three capsules each against 245 newly introduced IDs. The least clearance to those boxes is 10.2283 mm, between the quadrant 2 central handle and G46_channel. This is a bound for those new IDs only. The larger shoulder did not require changing the nominal tool geometry. The 38 new bodies above Z900 terminate at Y ≤−205.8 mm, outside the ±153 mm lateral band of the traveling panels and attached shoes. Panel translation has no Y travel except the explicit small offsets. Physical hand and external fixture space remain open.

## Evidence included

[Seated and extraction tests](fit.csv) compare the 48 installed bodies against the G47 parked assembly and each predecessor in the delta. All 178 close pairs have zero detected positive common volume above 0.00001 mm³. Eight maximum caps, eight straight fastener withdrawal volumes and eight sleeve withdrawal volumes clear their rigid neighbors at registration. All eight conservative underhead transition witnesses hit their own sleeve by 1.072068 mm³ each. Straight shank clearance therefore cannot establish fit. [Original-to-revised comparison](correspondence.csv) checks the 710 common IDs at or above Z900 against the L25 reference. There are 679 identical re-exported shape streams. The remaining 31 agree in bounds, centroid and volume to numerical precision, which alone cannot establish identical topology.

The 80 near-seat and 32 larger-offset figures above are from L25's archived tests. The optional extended whole-vehicle drift rerun in check.py is separate from the fixed evidence list. The frozen fit.csv and corridor report are independent of those extended results.
