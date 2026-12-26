# S45 removable cable fairing • parked CAD only

Use `python3 -B cover.py <S44-joint.zip> <G44-results-folder>` with CadQuery. The optional final flag `--verify` keeps the STEP and BREP in place during a replay. Read solids in `result/order.txt` order. Remove **only** 1711-S25_perch, keep the entire 1705 lead, disconnected 1706 end, saddle, clip, tray, guards and panels. The revised perch keeps the same outer boundaries and mounting holes. This is a ten-solid replacement with a net nine extra bodies, excluded from the canonical register.

## Geometry and interpretation

The modeled Ø4.8 mm lead is 873.00 mm long at its centerline. The cover wraps 476.37 mm of the existing loop, from the two straight sections at X −12 around the rear return. It changes neither bend nor length. The forward service loop remains exposed. The parked line is 8.2 mm from the nearest cover wall. The port height Z495 and disconnected saddle Z376 remain unchanged. No added tensioner, connector or hidden cable deletion. A real line requires retention, flex-life and bend validation including deployment and recapture. The shroud does not establish those.

The 212 × 149 × 25.5 mm ivory cover has 2.4 mm walls, four internal bosses and three 0.6 mm recessed paint lands at Y −210.4 (one navy, two orange). A broad outer face against the bed is a possible starting orientation. See ../print/plates.csv for the later slicer result. Flatness, support removal, clearances and coupon measurements remain open. This is not a print release.

## Proposed access order for review

1. With the separate perch supported on a dedicated fixture, evaluate four formed insert seats Ø6.1 in the 3 mm web at X −56, −24 and Z417, 445. Front flange Ø9 × 1, captive rear upset Ø9 × 2, body Ø6, developed M4 thread geometry represented by its major cylinder. Hardware is a fit proxy. Supplier grip range, forming clearance, clamp load, spin-out and pull-through must be demonstrated.
2. Preserve the original four structural seats and existing saddle. The Ø9.2 M5 head on the existing Ø8.2 opening leaves just 0.5 mm centered radial land. This is a **hold** pending a qualified joint, loss-of-fastener restraint and sheet bending review. No strength credit for the cover or the thin flange.
3. With power isolated and the lead supported, the nominal cover path is inward along +Y from the side. Keep the front slot open. The four M4 × 30 proxies face outward, have 3 mm hex recesses and sit 2 mm below the outer face. The Ø7.2 tool cylinder is an approach gauge only. On removal support the cover, withdraw screws outward and translate the cover along −Y before any original support service. Fastener captivity, hand space and real torque remain unresolved.
4. Checks are static intersections against S44 and internal pairs, plus G44 sampled branches against this delta. Eight discrete cover travel checks leave the line in place. The separate straight head, stem and driver cylinders cover axial access. This does not prove continuous arm motion, alternate cable shape, loosened fastener behavior, service on a complete powered assembly or independent retention.

## Mass and cost

The signed delta is +233.30 g. Remove the S44 56.604 g polymer planning row, add 126.412 g aluminum-equivalent perch, 139.173 g solid PETG cover and 24.321 g steel hardware. Aluminum for this candidate changes the assumed material. Density varies with hardware and print structure. No supplier, price or final material is selected. The current stock and tray cost rows must not be charged again. No fabrication, installation or energized test authorized.
