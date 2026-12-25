# N9 • Workshop review sequence

**Simulation and acceptance planning only.** Every stage requires a restrained, inert replica and separate future approval. Before any access, a qualified fixture must support the complete assembly independently of the neck fasteners, arrest it in both directions, react tool torque and capture loose parts. No such fixture is qualified. The underside catch can reach its seats **only after** door removal. It cannot provide initial support.

## 1. Establish thread and seat evidence

![Exploded coupon of the M8 and M5 station showing relief washer, deck and pilot](figures/pair.png)

The [pair section](cad/coupons.zip) uses +X,+Y. Four M8 centers are at X±62, Y−136 and +138. Four backup M5 centers use X±49 at those Y values. The 8 mm deck spans Z875–883 over the F3 plate at Z865–875. Retain the existing pilot stations. The head and shaft gauges contain no helical threads. All dimensions in mm.

| Station | Under-head seat | Tip | Gross tap overlap | Nominal underside clearance |
|---|---:|---:|---:|---:|
| [Bossard 1020862 M8 × 18](https://www.tme.eu/ae/en/details/b8x18_bn19/bolts/bossard/1020862/) button, AF5 | 884.6 | 866.6 | 8.4 | 1.6 |
| [Würth 00805 16 M5 × 16](https://eshop.wuerth.de/Hexagon-Socket-Head-Cap-Screw-ISO-4762-DIN-912-steel-109-plain-SCR-CYL-ISO4762-109-HS4-M5X16/00805%20%2016.sku/en/US/EUR/) cap, AF4 | 883 | 867 | 8 | 2 |

Proposed controlled steel washer, target 300 HV, OD15, ID8.50, thickness 1.60 with upper 0.70 × 45° relief to Ø9.90. Check actual under-head radius, hardness, bearing annulus, chamfer orientation and flatness. The [ISO 7092 stock comparison](https://eshop.wuerth.de/Washer-ISO-7092-steel-300-HV-plain-WSH-ISO7092-300HV-8/515005108.sku/en/US/EUR/) alone cannot establish relief or safe fit. Do not substitute a Ø8.4 stock hole. A 1 mm overrun below the original M8 locations would meet four posts.

[192 endpoint cases](cad/threads.csv) subtract thread runout and entry losses from available overlap and exclude the final 0.50 mm of plate. All tolerances below are imposed measurement challenges.

| Range | Bolt length ± M8 / M5 | Deck and plate each ± | Washer ± | Tip loss | Min tip clearance M8 / M5 | Min effective thread M8 / M5 |
|---|---|---:|---:|---:|---|---|
| Broad | 0.42 / 0.35 | 0.10 | 0.20 | 2 pitches | 0.78 / 1.45 | 4.68 / 5.45 |
| Screened | 0.15 / 0.15 | 0.05 | 0.05 | 1.25 pitches | 1.30 / 1.75 | 6.0875 / 6.30 |

Both assume up to 0.50 mm entry loss. The screened M8 result is just 4.87 full-form pitches. A [Bossard engagement comparison](https://assets.eu.ctfassets.net/0vp0u5uh75zd/3wPlDC2XQOYT3XOdwCk6lz/9a9282ffd29746a7a7f6b0149509f1cf/052_Length_engaged_thread_Fastening_EN_01_2025.pdf) for 10.9 in AlMgSi1 F32 above 330 MPa, M6–16, gives 1.6d or **12.8 mm** for M8, exceeding plate thickness. It does not establish this plate grade or qualify M5. Check reduced capacity of low heads. At 692.13 N with assumed 2× prying, the screened M8 ideal half-cylinder area of 63.56 mm² gives 10.89 MPa. This omits preload, unequal thread loading, bending and bearing losses. Assign **no torque or load rating**.

Require measured full profiles and runout, sectioning of representative samples, material certificates, clamp retention, actual bearing, post clearance, combined shear and uplift with single losses and qualified locking. Reject unintended contact, slip, stripping, relaxation beyond the verified limit or opening. If strength cannot be shown, return the plate interface for a deeper steel load path and a new joint calculation.

## 2. Review the independent cover fasteners

![Cutaway of the navy receiver, insert, teal door, cap and two transverse pins](figures/latch.png)

Four handed panels separate at |X|26, |Y|119 and Z974 with nominal 0.80 gaps. Short returns back three edges between Z896.9 and 975.3 with the main opening to Z970.6. Edge transitions remain probe risks. Keep existing quadrant retainers. Each cover has two [M3 × 16 AF2.5 caps](https://www.accu.co.uk/metric-cap-head-screws/152198-SSCF-M3-16-A2-BL) at |Y|140, Z908 and 950. In local outward coordinates each tip starts at 18, the [insert](https://www.ruthex.de/en/products/ruthex-gewindeeinsatz-m3-100-stuck-rx-m3x5-7-messing-gewindebuchsen) spans 20.7–26.4 and the cap spans 34–37. Check actual drive engagement against the modeled 1.30 recess.

Two proposed Ø1.6 formed aluminum pins per cap cross the tunnel at |X|49, ±2.85 from center height. Grip 13. Nominal gap 4.10 admits the Ø3.20 driver gauge while retaining the Ø5.5 head on overtravel. [128 axial corners](cad/door-stack.csv) assume 9.90–10.30 retraction. Minimum tip-to-door setback 0.75, head-to-pin gap 0.675 and assembled pocket floor margin 1.15. Verify radial engagement, pin upset, creep, impact, pull-through and torque. Losing one pin could release hardware.

A separate positive holder must maintain both retracted screws and capture the cover throughout any reversal. The two pins limit outward escape only. They cannot keep a screw from re-entering its insert. Reject freehand retention or an unverified magnetic pickup.

## 3. Check the path with independent support

![Opening with both deck fasteners visible beneath the installed restraint](figures/seat.png)

1. Verify isolation, fixture load transfer and positive restraint before access. Preserve all B2 stays, pitch lock, crown, cheek, eye and mast. Keep every other guard in place. The required holder and fragment trap remain undetailed.
2. Study one cover at a time. Retain both caps at the measured setback and translate along signed X away from center. The 240 mm clearance box tests all other parts except the local receiver and inserts. Six local lip samples per quadrant span 0.05–81. Check intermediate travel, wires and all grips independently.
3. With the cover absent, the Ø6 and Ø5 by 80 vertical gauges clear. The crown and fixture preclude assuming an overhead tool path. Study signed X approach from front or back. Keep the handle between 14° and 30° toward the outer side. An inward swing strikes the guard in all four quadrants.
4. Candidate [Tohnichi QL5N-MH or QL2N-MH](https://www.tohnichi.com/wp-content/uploads/specDim-QL-MH.pdf#page=1) quarter-inch drive bodies have ranges 1–5 or 0.4–2 N·m. These describe tool capacity only. Check 160 length, 11.5 head radius, 17.5 height including square, 100 hand point and Ø25.5 knob. Require a compatible [Wera 8740 A](https://www.wera.de/en/tools/8740-a-zyklop-bit-socket-1-4-drive/) AF4/5 or verified equivalent within Ø13.5 × 28. The [CAD boxes](access.py) bound a 150 centerline with 13 radius from Z891 to 938.5 and a ±28 grip strip along stations 70–130. Verify actual drive insertion, ratchet reset, posture, reaction load and calibration range.
5. The transfer comparison assumes M8 and washer leave first, then M5. Capture envelopes are Ø16.3 and Ø14 with a 26 axial stroke and 17 × 17 plan section from Z900 to 938.5 toward signed X. Only 2.1 separates the upper wrench gauge from the proposed lower catch at Z940.6. Verify a positive parts carrier, washer orientation, support and containment. Model return in reverse, maintain both cap setbacks to full seating and positively verify thread starts and retention before releasing any holder. No safe transfer sequence is established.

## 4. Stage qualification samples

[Eleven native coupon pieces](cad/coupons.csv) preserve actual mating faces from one station. The [four STL trials](cad/trials.zip) are independent, centered singly on a nominal Creator 5 Pro 256 mm cube in installed orientation. One cropped door is common. Choose one receiver trial at a time with Ø4.0, 4.1 or 4.2 pilot. The Ø4.6 brass envelope is **not** a drill size. [Mesh checks](cad/trials.csv) report paired directed edges, positive volume and less than 0.018% relative volume error. No slicer result, printer profile or production part follows.

First review tool reach and support removal in an offline slicer. Future separately authorized samples must establish actual hole sizes, distortion, insert seating, pullout, axial and radial retention and pin tooling in the intended material and orientation. Then qualify the paired metal joint and independent support on a contained dummy. Last, require probe, filament, hair, impact and single-loss tests under measured deflection across every edge and opening. Reject any access to a hazard, trapped probe, released part, cracked guard or unsupported intermediate state. Retain the [mechanical hold](restraint/README.md) and [closed badge](keeper/README.md).

[520 actual mesh sections](results/sections.csv) sample each STL at 0.20 mm layer centers with a 0.10 mm XY grid. Flag occupied centers more than 0.20 mm outside the prior section, treating the first layer as supported. The door has 37 flagged layers and the three receivers have 21, 22 and 22. Peak flagged areas at Z8.5 are **390.82 mm² for the door and 223.84 mm² for each receiver**. No whole connected island was isolated in this grid. These broad ledges make support access a hold. This geometric screen omits extrusion, bridging, cooling and slicing profiles. Prove removal without damaging the screw tunnels, transverse pin bores or insert seats before accepting any orientation.
