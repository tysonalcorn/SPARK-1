# Detached housing and harness review

**CAD only. Keep the inspection holder separate from all vehicle parts and from the horizontal or upright stands.** No energized specimens, cells, charger, circuit board, host, crimping or printer jobs. The two electrical systems must remain isolated. A loose housing can contain a metal retention spring even when no contact is installed. Do not infer electrical isolation from plastic color or from the shape of a key.

## Detached study

[Seated STEP](checks/housing.step) and [exploded STEP](checks/sequence.step) are two poses of the same 42 original solids. [Index](checks/housing-index.csv) gives component IDs, ordered bounds and volumes in each pose. [Clearance report](checks/clearance.csv) includes expected interference and negative controls. The block is 96 × 128 × 25 mm. The study uses an SB50 body gauged 48 × 35.1 × 15.9 mm and a horizontal PP pair reserved as 24.6 × 16.8 × 8.4 mm. These are simple envelope solids, not copies of connector CAD. Verify actual rail, rib, polarity, dovetail, spring, tolerances and connector type before accepting any specimen. No mating clearance is implied.

| Gauge | Commercial specimen for later review | Interpretation |
|---|---|---|
| gray | [Anderson 992-BK](https://powerwerx.com/anderson-992-sb50-housing-gray), one | SB50 family example. Require actual key and orientation. Gray and black can intermate. |
| red, black | [Anderson 1327 and 1327G6](https://powerwerx.com/1327g6bk-anderson-powerpole-housing-black), one each | Standard PP15/45 loose housings. Keying and stacking are not polarized by color alone. Confirm PP45 OEM variant. |
| sb_cord ±1, pp_cord ±1 | Four **solid unconnected** Ø6.2 / Ø4 polymer gauges | Exposed lengths, pitch and flange shapes are deliberate inspection features only. No conductor or connector modification. |
| block, sb_lid, pp_lid | One block and two independent blind covers | Separate top access. No energized contact or battery restraint. |
| bolt / top / under / nut | Eight M4 × 35 screw proxies, sixteen washers and eight nuts | Model Ø7 × 4 heads, Ø9 × 0.8 washers, 7 AF × 3.2 nuts. Thread, locking method, hand space and material qualification held. |

Reference [Anderson SB50 data](https://www.andersonpower.com/content/dam/app/ecommerce/product-pdfs/DS-SB50.pdf), [historical dimension sheet](https://www.competitionsupplies.com/1/1/file/1/sb50_specs.pdf) and [PP15/45 data](https://www.andersonpower.com/content/dam/app/ecommerce/product-pdfs/pp/ds-pp1545.pdf). The SB50 mated length of 81.3 mm exceeds one housing by about 33.3 mm. Average wire-to-wire mating forces of 44 N low and 67 N high are neither upper bounds nor latch or cable-pull ratings. Actual 5915 high-force 12–10 AWG contact compatibility, charge contacts, OEM lead lengths and strain limits require a supplier-supported assembled harness. No conductive contacts are included. Do not substitute a load-break plug or credit any body as a service isolator.

### Digital inspection order and failure controls

1. View the individual well without its lid. Keep the base independently supported with access to both faces, outside the vehicle. A flat table would obstruct the underside nuts. The comparison does not supply that support.
2. Check label and key at the housing body. With the test piece unconnected the upper opening allows a vertical envelope with +0.4 mm per side. A +0.81 mm per-side oversize hits each pocket. Two tine gauges per well span 8 mm in X and 3 mm in Y. They enter without the cover, and the fitted cover blocks them.
3. Check the rear test-cord paths separately. The four plain sections can escape axially. Integral shoulders on the inert gauges interfere with the pockets after 1.5 mm axial shift in all four cases. The +0.4 mm insertion envelope leaves 0.15 mm shoulder clearance. The smaller well has about 0.5 mm web between shoulder pockets. Require a manufacturable web and load proof. No retention claim for a flexible wire. Do not glue, mold around or cut an OEM cable.
4. Inspect each blind lid, washer, through-screw, bottom washer and nut in that order. All eight Ø12 driver and eight Ø13 opposing socket gauges clear the isolated assembly. Axial and lift interferences are deliberate. A fastener backed out or one lid missing removes the corresponding barrier. No loose-part captivity, thread torque or clamp approval follows. Check component entry, unsupported changes, loose screw fall and support before approving a future coupon.
5. Reverse the order under positive support for removal. A housing that needs wire pull, a hidden catch or an obstructed fastener fails inspection. No transfer to the vehicle is permitted.

## EE41 interface challenge

R45 reported the longer straight driver blocked and all three keeper/index pins vulnerable to axial loss. Replay the 443-key **S41 plus G41 upright comparison only** with the 14-part EE41 coupon. Neither the 495-piece footing option nor the rejected overhead head assembly is in this check. [Tool results](checks/tool.csv) and [key poses](checks/keys.step) are a separate comparison, not additional mounted hardware.

[Wiha 01123](https://digicat.wiha.com/tools/l-keys/wiha-individual-key/hexagon-socket/l-keys/01130) provides a 2.5 mm L-key reference, 57 × 20 mm, pending the actual socket and engagement. At X62 and Z338/368 the original Ø10 approach along Y from −310 hits post1_-1. The alternative approaches from +X through a centered corridor, advances the short leg to the seating face, and sweeps a 60° sector about Y. The enlarged rectangular bounds and 13 angular samples per axis clear the hard shapes. A 28 mm Y-width finger gauge leaves 2.95 mm. A 40 mm glove block hits leg1_1 at both locations. The solid screw head has no recess, so only its intended engagement is excluded from the bit comparison. The hand re-index, key bend and engaged depth have not been demonstrated.

**Reject installation.** The older transverse pins still have unobstructed extraction paths and there is no independent retention of the lifted body. A concurrent S42 back-stand study also shows a socket/reach and two cradle conflicts. Keep the stand clear of the EE41 article. No cut through the bench plate, controller, battery guard, beam or body.

## Future cold service evidence

Only after separate approval of a qualified integration, require independent positive support of chassis, payload, arm and pack before any latch release. Establish charge and host separation, no automatic reset, locked source isolation, verified absence of energy downstream and covered still-live OEM outputs. Keep protected test points separate for both supplies, including charger and externally powered paths. Require guarded terminal parking outside the transfer sweep and a handling fixture rated for the complete pack plus cradle, independent catch and a measured no-runback path. Confirm the newly seated path, polarity, retention and two independent grant conditions prior to any fresh manual permission. No tool path in this package is an instruction to disconnect, charge or operate equipment.
