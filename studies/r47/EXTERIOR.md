# R47 appearance and fit review

**The S43 exterior needs revision.** The approved S04 front had an ivory shell with a stepped lower face, navy register, inset orange flash, dark-edged tray, patterned crown and close ear pivots. The original Utility Arms concept shows how the folded hand and cabling tuck against the body. S09 adapts that language to tall proportions, long links, a distinct elbow, protected forearm, layered wrist and two-tone pads. Keep one useful long arm and a clean opposite pod. Compare silhouettes at matched projection and scale. None of the pictures supplies fabrication dimensions.

## What is actually in the CAD

I inspected all three references and the S43 full exterior, matched all 1,977 CAD IDs to the view and paired inventory and measured 93 relevant solids in exterior.csv. The following differences have different causes.

- **Wheels and palette.** Four Ø180 × 141 mm black cylinders are G25 caster swept volumes. The two modeled drive tires are Ø141 × 31 mm. Keep the drums in the clearance view, with a contrasting wireframe or explicit key. For the appearance view, show only real wheel geometry and explicitly label any absent casters. Never substitute the S09 wheel set for this drive. W9 pod crowns, slots, navy panels, hub caps, flashes and fasteners still exist. Both D14 fascia and accent were assigned the identical gray 96A6B0. Give the actual separate pieces navy 203E5E and orange E5671D finish assignments and record them in the manufacturing schedule. Re-establish the S09 front grille only after checking the bumper stroke, dust, sensors and backing.
- **Head.** The visor, Ø79.8 mm amber diffuser, Ø113.1 mm clear guard and three cheek bars are present. The renderer skips the clear guard and has no optical simulation. The bars are on +Y while the exterior is viewed from −Y. The empty-looking cheek on the visible side contains real camera geometry. Preserve the camera, status, shutter and guard. Restore upper navy/orange crown sectors on actual segmented surfaces with masks and measured seam registration. The 80 mm ribbed N9 neck is physical. Hide exposed support rails behind removable split skirts only after rechecking the early driver paths, pinch guard and rotary motion. Show no invented pivot, tilt or animated eye in a hardware-only illustration. For L22 preserve the sight and guard envelopes around H9_GL, H9_IR, H9_S04_visor and the 1,219.2 mm mast datum. Check the full installed body against the selected head before showing a combined exterior.
- **Arm, cable and tray.** The 171 mm diameter shoulder caps, long exposed G28_F_yoke, block palm, S25_line loop spanning 334.8 mm fore-aft and plain 162 × 226 × 24 mm tray are modeled. The white V25 inlays are only 0.09 mm thick in the side direction. Use a documented finish there or verify printable thickness. Use slim split link covers, rounded joint rings, dark pad faces and a retained navy tray edge with a short orange front lip. Validate door clearance, connector grasp, pinch and cable bend, hand approach and tray fasteners before adopting real new pieces. Every 100 g added at the extended fingertip costs about 0.43 N·m at a 440 mm elbow lever and 0.74 N·m at a 755 mm shoulder lever. Trim cannot be free in the load model.

## Isolated CAD contribution for S44

The optional r47-cowl-study.step and exterior.py use the exact early S44 cowl datums in model.py at SHA-256 `51db310fee4950e14e7a28eb528dfe41319a59661fae38d412ec646ef424ce40`. This is an interface suggestion for the systems lead. It is outside the frozen S43 comparison. The two input halves each reproduce 147,946.34 mm³. A 0.8 mm outward relief recovers the diagonal lower orange flash, navy sill and paired vertical and three horizontal dark ribs. The ribs are closed decorative features with no cooling credit. Apply the finish to the actual top faces. The STEP is uncolored. The function `decorate(h,s)` accepts each pre-drilled half in the assembly coordinates and returns the union and feature list. Reapply only after checking that the current half and its coordinates still match.

The two valid solids reimported. Extra mass is 5.53 g at solid 1.27 g/cm³. The 2.4 mm wall, four fastener axes, straight 1 mm seam and separate halves are preserved in this detail. The additions stay at least 10.73 mm from four Ø16 × 150 mm driver gauges. Nine individual swept boxes of the raised details over +250 mm clear the L21 reference solids. This narrow check excludes any change to the inner metalwork, fastener service, wire parking and full cover withdrawal. Repeat on the selected assembly. Use independent metal retention for the battery and captive panel hardware. The skin carries no base, tray, arm or restraint load.

Each revised half has an axis-aligned extent of 124.8 × 109.5 × 200 mm. With the split plane down, a nominal 5 mm brim around the footprint requires 134.8 × 210 mm and 109.5 mm height. That is a dimensional comparison to the 256 mm Creator 5 Pro cube only. Inspect actual contact strips, overhangs and supports, run an exact single-tool profile with finish applied later, and check tool travel and cooling. If using multiple colors, include the actual prime tower. Test seam, registration, paint clearance and screw coupons first. No slicing or physical test of these parts was performed.

## Reference identities

Images were inspected and excluded from redistribution. Exact SHA-256 values follow.

| Reference | SHA-256 |
|---|---|
| Utility Arms | d6fb42b2d1956414b02a1a84666469731b396c3a856948c3169b668d67142a47 |
| Approved S04 | 7694e8301af0a69bd5821a2b45d6d4eaa10bf904f8233e3566ebff54dc69503b |
| S09 full shell and internal views | 440187bc88a0b8a4af531239cd8d8f3e8358dbd2b6c80c1734b2f74938c269b3 |
| S43 exterior.png | 95a842699cdef9be9e4c8aea0d0c3f0d18553201f74f9464288dbb06111c7132 |
