# SPARK-1 • L22 head, fixed tabletop mount and separate rotary interface

**Digital review only. Retain the parked baseline.** No safe lifting, owner installation, fabrication, battery, recording, powered drive or autonomous operation is released. No parts were ordered or tested. None of the assemblies qualifies a moving base.

![Matched-scale tabletop CAD](SPARK-1-L22-Head.png)

## Decision

Advance the **fixed tabletop arrangement** to independent buildability and optical review. Its 702 solids include the same expressive gimbal, shutter, camera, status lamps, antenna and 80 mm protective collar as the chassis design. A single machined plate, six tapped posts and an upper cap keep the module supported in one place. There is no rotary coupling, motor or assembled-head transfer in this configuration. The base, foundation and independent capture still need proof.

Keep the high-race direct drive **conditional**. The 1,951-body S43 reference carries a 4.752 kg modeled upper package. A complete working head will weigh more. The smaller bearing has a bounded static-load case, but the motor misses the low-temperature holding target and lacks a safe power-off reaction path. Continuous yaw remains a design objective. Pitch stays mechanically parked. The rotor must never rely on motor holding torque, cable drag or the floating slip-ring tab to retain the assembly.

![Matched-scale S44 interface study](SPARK-1-L22-Assembly.png)

This second pair uses the **separate 1,964-solid staging model** with the S44 cover, tray, arm trim and R47 relief. The vehicle is the project reference chassis, with the S44 parked cassette. It is not a Hermes product model. The comparison includes the drive tires and arm actuator envelopes. The four caster sweep drums and four tool-clearance volumes are absent from the illustrations. Installed caster hardware remains an open item.

| Review item | Finding |
|---|---|
| Tabletop | 3.77546 kg on 3.13188 kg of positioning plate and site screw estimates. Excludes worktop, real cables and safety fixtures. |
| Chassis | 4.75154 kg, including the whole catalog motor and bearing, four stays, guards and six post screws. L21 was 7.23254 kg including 63 g motor leads. |
| Missing mass | The 3.5 kg target cut from the 8.50529 kg L20 reference leaves only 253.75 g for outstanding hardware. Adding 500 g instead yields 5.25154 kg and saves 3.25375 kg. |
| Fit | 289 positive-volume comparisons with zero new nominal clashes, 83 STEP/BREP exchange checks. A 0.35 mm offset fouls the antirotation slot. |
| Access | All 16 lower fasteners clear three staged gauges each and become obstructed after complete closure. Two additional fork fasteners need a short key. |
| Body | The B60 reference pack and the neck cannot coexist upright. Lateral plug relocation is a packaging requirement, subject to actual connector and case design. |
| Release | No release. Separate proof of retention, loaded seams, real thread and shoulder fits, thermal duty, cable flex, privacy and braking remains essential. |

### Review files

* [Camera and shutter close-up](SPARK-1-L22-Optics.png) locates the real lens, annular diffuser, mechanical shutter and separate power lamps.
* [S44 and EE44 handoff](SYSTEMS.md) gives current centroids, alternatives, balance and the five rejected spring brake fits.

* [Appearance and coordinate conventions](APPEARANCE.md) covers S04/S09 differences and the edit-ready [colored STEP](finish.step).
* [Mechanical and power limits](ENGINEERING.md), [stage order and gates](SERVICE.md) and [replay](REPLAY.md) explain the modeled scope.
* [Head mass](mass.csv), [incremental sourcing](delta.csv), [S44 receiver and trim additions](s44-final.csv) and [S44 retirements](s44-retire.csv) are separate from the project BOM.
* [Bench](bench.zip), [S43 vehicle](vehicle.zip), [S44 staged comparison](joint.zip) and [rotary clearance gauges](rotary.step) are separate. Never combine the alternatives as installed mass.
* [Earlier geometry-only plate](SPARK-1-L22.png) compares straight and off-axis eye poses. [Earlier neck section](SPARK-1-L22-neck.png) includes the old analysis overlays. Use the new studio plates above for the proposed finish.

Original SPARK-1 engineering studies under the project MIT license. Dimensions are millimetres, +X forward, +Y robot left, +Z up. All listed supplier dimensions are study inputs. No vendor CAD, source artwork, manuals or proprietary software are distributed.
