<!-- SPDX-License-Identifier: MIT -->
# S64 · What the doorway actually needs

**An ordinary manual opening is unresolved.** All 160 approaches in this family intersect. Only 24 meet the elbow range through their sampled travel. All 40 sampled releases encounter an obstacle. The 111 positive overlaps in the 160 closed continuations are conditional on already obstructed paths. No case demonstrates re-latching. Two [small STEP models](gauges69.md) isolate the jaw and palm problems.

## The arm reaches before it runs out of orientation

A horizontal wrist, a centered grip on the near lever, no sideways tire motion and no independent wrist yaw couple base heading to lever orientation. With shoulder height 930 mm, links 315 and 305 mm and 161.4 mm effective forward offset, the elbow interval 125° ± 3.77213° permits a common extension of only **429.581–446.549 mm** across the first three heights and their depressed endpoints. At 1,219.2 mm no extension meets the 390 mm minimum. Reach alone would miss the following constraint.

For leaf angle t and relative skew u, the S64 centered path has du/dt = 1 + (90 cos u − d R sin u)/(X + 11). Here d = +1 for push or −1 for pull, R is width + 19.2 − 65 − 80 mm and X is extension. Start the comparison at 15° open, already granting signed skew as favorable as −15°. The [independent integration](constraint69.py) minimizes the positive derivative on each 0.005° skew interval, even allowing extension to vary opportunistically between limits. With the cuff screen and the first three heights, the palm reaches the known 30° skew conflict **no later than** these leaf angles, rounded outwards.

| Clear width | Push | Pull |
|---|---:|---:|
| 812.8 mm | 68.25° | 50.00° |
| 914.4 mm | 74.99° | 49.97° |

These are optimistic upper bounds under the stated constraints. A new wrist joint, sliding contact or handoff changes the equations. Check one such motion end to end with the real hand, tray, leaf, return spring, latch, available jamb space and people clearance. A different starting reach alone cannot remove the conflict under this model.

## A held door requires its own approach

With the folded arm, 459 of 480 sampled strip widths remain positive. All 40 fully open examples have a positive interval. These are height-specific projections along straight paths, using frozen part envelopes and rectangular door hardware. At 812.8 mm clear width, a 930 mm handle, ±2° heading and 25 mm padding, a fully open push door allows the following lateral intercepts measured at the doorway plane.

| Hinge seen on approach | Intercept at 90° (mm) | Near-open zero-width angle | Signed width at 88° |
|---|---:|---:|---:|
| Left | −42.156 to +58.158 | 83.042° | +71.336 mm |
| Right | +82.836 to +105.895 | 88.293° | −3.942 mm |

The allowed intervals are separated by 24.678 mm. The robot needs different approach lines. Negative projected width rules out this padded straight-path screen only. [Projection replay](door69.py) also checks the lower lever. No universal centerline follows from the nominal body width.

At 60 mm/s, the stowed vehicle needs 27.02 or 28.71 seconds through the modeled sweep including its own length, plus verification and stop time. Assuming two additional seconds at each end brings these to 31.02 and 32.71 seconds. [US Access Board §404.2.8.1](https://www.access-board.gov/ada/chapter/ch04/#404281-door-closers-and-gate-closers) describes a minimum five seconds from 90° to 12° for applicable closers. It provides no guarantee of a stationary fully open interval. Even an authorized separate operator requires positive confirmation of continued clearance, a safe response to loss of opening, clear egress and normal closure and latching. Without that evidence mark the route unavailable. No wedging, emergency use or access bypass.
