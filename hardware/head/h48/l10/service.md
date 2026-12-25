# Integration and service

**Keep closed, restrained, independently supported and isolated.** These are fixture dependencies for review only. Actual leads, service locks, catches and positive retention are unqualified. No service or build approval.

| Item | Body coordinates in mm | Candidate hardware |
|---|---|---|
| Front C1 | Base (253,0,500), beam Z529.8 | Four M2.5 × 8 up through 5 shelf on 43 square |
| Rear C1 | Base (−248,0,504), beam Z533.8 | Same, yaw 180°. Both pigtails inward |
| D455 | Rear seat (180,0,720), rotate +10° about Y | Two M4 × 10 from behind at Y±47.5, grip 7. Cover uses M3 × 40 pair in frame with 32 grip |
| Bridge | X95…102 Y±134 Z648…694 | Four additional [14122](https://8020.net/14122.html) slide nuts at Y±125 Z658/684. At +Y, X72 and 23 spacer, M5 × 35. At −Y, X82 and 13 spacer, M5 × 25 |
| Front carrier | X166…287 Y±78 Z495…739 | Four Ø14 × 64 posts along X, Y±63 Z659/683. Each tapped M4 both ends. Two M4 × 16 each with 7 and 6 grips |
| Rear carrier | X−282…−166.6 Y±42 Z499…687 | Existing four IO14 posts Y±30 Z660/678. M4 × 16 through 6. Verify actual threads |

[Scanner drawings and electrical limits](source/lidar.md) · [Depth manufacturer and plug datums](source/depth.md) · [Socket cap dimensions](https://www.wasishop.de/pdf_datenblatt/din912_en.pdf#page=1)

Case, turret and thread shapes are simplified gauges. Never drill to a thread major diameter gauge. C1 bores Ø3.4 permit 0.45 radial with 0.167 left after a 0.283 pitch challenge. Ø4.5 head leaves only 0.55 centered radial land. For C1 and depth, nominal intrusion 3.0 with ±0.20 underhead and ±0.15 grip gives 2.65…3.35 against a 4 maximum. Discounting two pitches gives only 1.75 C1 and 1.25 depth. Verify seating, full depth, stripping and clamp retention on restrained coupons.

Assume a 9 × 9 × 3 M5 block at 1.5 under the extrusion lip. Both bridge screw lengths project 5 inside the extrusion. Only 0.5 extends beyond each nut. Nominal radial space is about 0.13 at the 5.26 slot mouth. Measure runout, backing, actual slot, thread starts, bearing, tip and lip pullout. [307 nearby solid pairs](check/pairs.csv) show no common volume above 0.00001 mm³. [55 access cases](check/access.csv) include six blocked approaches. Coincident faces and kernel false zeros require independent checks.

## Fixture order

1. Prove independent two-way support, catch, torque reaction and access on a separately contained dummy first. No actuator, friction, loose support or single-screw credit. Isolate battery, rotary feed, Ethernet and USB, verify absence, close optics and hard mute.
2. Bare frame stage only. Insert nuts before extrusion-end closure. Attach four front posts to loose bridge from behind, Ø6 axial tool gauges. Register sleeves and bridge with Ø9 driver before skins. All four later root paths fail. Check matching trim and Ø18 pass holes around Ø14 posts. Resolve grommets and relief guarding before closure.
3. Bench carrier stage. Keep depth cap closed. Support D455 independently for two screws from behind with Ø8 tool gauges. Both paths hit trim and E25 if attempted in place. Four C1 screws per station have Ø6 axial corridors below. Verify actual seated sockets, locking and gland before seating either carrier.
4. On a future contained service mockup, brace each module separately, retain leads, release strain relief and then the two USB locks. Pull the plug straight down by its body before disturbing the camera. Disconnect fixed C1 inboard with service slack. No tug on its captive lead. Remove four outer M4s under positive capture. [Exchange boxes](check/access.csv) clear forward to X512 and aft to X−480 once fasteners are absent. Actual lead, finger and catch sweeps remain open. Return in reverse order, verify restraint, blind plugs, privacy and datums without power.
5. [K10](neck/README.md) lower six anchors precede deck placement. Four L9 doors expose upper screws only. Keep independent restraint and stays throughout. Screened M8 engagement 10.5375 includes pilot, only 6.5875 in pad. Require 9.6 comparison with qualified walls and measure full thread directly. The wider alignment case fails. A lost lower anchor, partial post walls, pilot strength, torque and independent fall arrest remain open. Workshop-only eye and rotary service. Keep the [yaw and pitch locks](../l9/restraint/README.md) intact. The early yaw clash and low-lift 0.12 pin mismatch remain.

## Lead and load limits

Fixed C1 cable gauges Ø6.4 at R16 enter front Y0 Z627, rear Y0 Z622. USB relief Y−37.01 Z630 nominal. [Cable checks](fit.py) include two USB datum interpretations at 6.14 and 14.26 from rear, 26 × 14 × 50 pull box, Ø4.8 lock tools and a Ø6.4 R30 cable. These chordal screens end inboard at local cutouts. Verify actual bend radii, slack take-up, connectors, tool swing, strain clamps, full runs and electromagnetic compatibility. No dynamic flex or USB on ordinary rotary contacts. Fixed FU needs two independent scanner interfaces at 460800 baud with protected supplies and one SuperSpeed D455 connection. Direct Pi USB startup fails. No hub selected. Preserve isolated rotary Gigabit candidate and absent power under [L9 limits](../l9/power/README.md). No Ethernet, camera, motor or acoustic release. Require a physical capture disconnect, hardwired actual-live indicators and opaque-shutter state feedback before capture.

[Load screen](check/loads.csv) uses net 2.70 aluminum, 7.85 steel and 1.27 PETG g/cm³. New non-skin hardware 1,102.46 g, changed trim −12.09 g at full density. Include 127.6 g D455 and [110 g per scanner comparison](https://www.erikore.com/en/product/rplidar-c1-fusion-lidar-featuring-high-definition-8183) at geometric centroids. Verify actual revision, leads, caps and mass. Fore with bridge 1,065.58 g, rear 384.48 g excluding retained posts. These are gross carrier groups. Subtract previous yoke, hardware and both reused sensors before any vehicle delta. Separate neck rail increment +184.18 g.

At 4.5 times vertical gravity the front and rear comparisons about X72 and −106.6 reach 47.02 N / 4.67 Nm and 16.97 N / 1.73 Nm respectively. Prior to any release require force and moment reaction fixtures, independent capture in every direction under one fastener loss, impact and snag analysis, surveyed deflection ≤0.2° and no slip or permanent set. Guard the 6 × 10 front legs and exposed rotating windows without masking their fields. No stress concentration, impact rating, catch proof or loaded service credit.

[EE34 interface comparison](check/bay.csv) uses only the 63 new sensor and trim pieces. Pack plus 3 and terminal gauges clear, but an installed vertical exchange intersects the bridge and four posts. The larger vertical fixture also hits trim. A lower X−115…637 Y−60…102 Z223…403 comparison clears these new pieces by at least 89.5 mm. Require a separate restrained low cassette, whole-vehicle route, load and stability proof, dead-front contacts, isolation, keyed retention, removal interlock and battery qualification before considering any exchange. No live swapping or ownership of a pack change here.
