# SPARK-1 • L20 head engineering review

**Keep the isolated commercial dock as the next interface to review. Hold physical assembly and operation.** The detached head requires no robot, arm, portal, rolling chassis or wall support. Its nominal camera, iris, mast and crown geometry is present in [dock.zip](dock.zip). The support is an industrial coupling study. It is expensive and does not establish a safe home lifting procedure.

![Detached head and attachment disc](SPARK-1-L20-dock.png)

## Three separate digital configurations

| Study | Ordered solids | Purpose | Decision |
|---|---:|---|---|
| [Commercial dock](dock.zip) | 609 | Isolate the eye and upper on a mechanical coupling | Retain for stationary, qualified-workshop interface review only |
| [Neck on four dimensional rails](table.zip) | 753 | Check the neck, collar and tool paths at the correct bed heights | Use as a dimensional gauge only. No custom support is proposed for use. |
| [Neck against frozen footed tower](tall-rejected.zip) | 1,225 | Check whether the nominal parts occupy the same space | Reject the installation even though seated volumes clear |

No study represents the whole working robot. Keep L12 and the public baseline parked. Nothing was fabricated, printed, purchased, powered, moved or recorded. All rendering comes from original CAD. Commercial product blocks show interface reserves. The visually hidden clear shield remains in the geometric assembly. The iris color is illustrative. The fixed-pitch comparison retains the independent azimuth and elevation eye, 56 iris LEDs, UB0234 camera, physical privacy disc, power indicators, antenna stem, touch conductors and halo. It grants no field of view, lighting, gaze or mast travel assurance. No new stationary audio or navigation hardware has been fitted.

## Bearing and drive decision

| Bearing | Dimensions in mm | Mass | Catalog C / C0 | Calculated precision factor |
|---|---:|---:|---:|---:|
| IKO CRBF3515ATUU | 35 × 95 × 15 | 0.66 kg | 17.3 / 20.9 kN | 2.48 |
| **IKO CRBF5515ATUU** | **55 × 120 × 15** | **0.96 kg** | **20.1 / 27.7 kN** | **4.20** |
| IKO CRBF8022ATUU | 80 × 165 × 22 | 2.63 kg reference | 51.1 / 72.0 kN | 14.29 |

These factors are for the new axial locations, 5.5 kg, simultaneous 4.5g per axis, 50 mm offset in both horizontal directions and an additional load factor of 3. They screen the bearing alone. The middle size clears the manufacturer's precision criterion of 3 with less mass and height than the 80 mm option. This is a component choice for further engineering only. See [selection and loading](DRIVE.md).

![Axial bearing and motor section](SPARK-1-L20.png)

## Practical implications

- The isolated upper and six crown screws total 2.125 kg. The interface disc adds 0.424 kg. Including the commercial adapter and a 60 g fastening allowance gives 2.879 kg. The commercial master is stationary and outside this estimate.
- The complete neck study adds about 8.505 kg above its receiving structure, including guards and hardware proxies. The rotating parts subtotal is 3.323 kg before the inner race and harness. Even assigning the full 0.96 kg bearing leaves about 1.217 kg to the adverse 5.5 kg case. That arithmetic does not set a payload limit. The stationary drive support must carry the full assembly. The four comparison rails, spacers, fasteners and pins add 2.770 kg. The external 305 mm square site boundary is excluded.
- The $1,081.13 bearing is $182.75 above the smaller sealed option. [Incremental references](delta.csv) give $1,120.53 for the priced part of the neck, $47.55 for the guard stock and fasteners, and $1.02 for the shared crown screws. The $168.77 comparison gauge and the $1,762 commercial coupling are separate scenarios. The $642 adapter listing showed zero stock. The complete head, motor, rotary package, frame and adapter machining, external support, brake, electrical work and labor are unpriced. No total, quotation, procurement recommendation or vehicle BOM change is implied.
- A separate side exit and verified mounting arrangement for the Gigabit rotary unit remain open. Both straight downward outlets fail. No ordinary contact is credited with carrying camera data. The sensor, consent and stop requirements remain in force.

Read [service and commercial limits](SERVICE.md) and [replay and exact inputs](REPLAY.md) before interpreting the checks. The next decision depends on supplier interface confirmation, independently rated restraint, real measurements and acceptable installed mass and cost.
