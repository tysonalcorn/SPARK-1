# Why the frame remains on hold

The design replaces an earlier tapped end with an integral pilot, steel cross barrel, through screw and washer. Its goal is a separating and lateral load path independent of friction on the shell or foot.

| Case | Desktop finding |
|---|---|
| [Missing post](../validation/face.csv) | At Z208 the S30 peak reaches 8.125 kN. Shifting one compressive contact 10 mm raises it to 8.372 kN. |
| [Lower cut](../validation/bounds.csv) | At Z147 the comparison reaches 9.439 kN axial. The lateral screen reaches 5.824 kN. The local challenges round up to 9.50 and 5.90 kN. |
| [Barrel](../validation/barrel.csv) and [clamping](../validation/clamp.csv) | The 15 mm barrel screens near 585 MPa against a conditional 724 MPa material value. At 30% prying it reaches about 761 MPa. Only 1 of 27 initial clamping cases has an overlapping interval. |
| [Distribution](../validation/distribution.csv) | Only 5 of 36 alternate span, spread, thermal and scatter cases overlap. Treat these separately from the first study. |
| [Carrier](../validation/heels.csv) | The 5,519 N challenge on a 73 mm arm divided by 6 + 17 mm bolt arms gives 17,517 N per screw at ideal sharing. This already exceeds 16,700 N M6 proof. Unequal reactions raise the larger load. |

The screen resolves force and two overturning moments at the surviving coordinates. The 3 g fixture comparison and 1.5 factor are imposed sensitivity cases. They do not describe a commanded acceleration or prove that the floor can provide the reactions.

Independent review found a 1.140 mm residual slot ligament at six sites. Approximately 5% prying or 1.71 K fully restrained differential can close the narrow preload window. One separate fixture sensitivity reached 56.564 kN against a 56.3 kN proof comparison before preload. These findings are outside the included numerical replay. A later direct-plate proposal was rejected after panel clashes and tool obstructions.

## Mass and cost

The [mass scenarios](../validation/budget.csv) change the nominal case by +0.823 kg to **64.338 kg** with the base targets. The broader estimate with stressed base targets reaches **74.625 kg**. Neither includes a qualified independent arm arrest or external supports. [Prior allowances](../validation/prior.csv), [signed changes](../validation/swap.csv) and [supported mass inputs](../validation/supported.csv) are estimates. Do not infer handling capacity from the volume of a component envelope.

A US catalog comparison priced one [7075 plate](https://www.onlinemetals.com/en/buy/aluminum/1-aluminum-plate-7075-t651/pid/9714) at $621.66, one [4140 round bar](https://www.onlinemetals.com/en/buy/alloy-steel/0-625-alloy-steel-round-bar-4140-cold-finished-heat-treated/pid/mp-00002456) at $18.43 and a 100-piece [M8 screw pack](https://www.aftfasteners.com/m8-1-25-x-35-mm-metric-socket-head-cap-screw-12-9-coarse-alloy-din-912/) at $20.17. This **$660.26 historical stock comparison** excludes the deck billet, custom washers, machining, testing, certification, shipping, tax and other systems. Lot strength remains unverified. No complete robot quote is available.

## Operating limits

- The representative 720 Wh pack has no qualified startup, runtime, removal or charging procedure. Keep the pack and host isolated.
- Wheel fit cannot resolve traction, sudden lock, whole-wheel loss or sill descent. The deployed arm must inhibit drive. Door passage needs a separately validated strategy and measured hardware forces.
- A moving eye and mast require cable clearance, independent retention, verified current limits and physical privacy controls. Rotary data transfer remains unqualified.
- Survey and workstation functions are design goals for explicitly authorized use. Physical shutter, mic mute, independent approval for input, video and export, visible state indication and tethered drive inhibition remain necessary. No recording, input, transfer, host connection or operating software is included.
