<!-- SPDX-License-Identifier: MIT -->
# Optional CAD inspection · no build

The text review includes the exact results of independent model inspections. If this selection also includes geometry, look under `L46/studies/l46` for the original design inputs and `cage46.step` and `direct46.step`. Both are **rejected studies**. The alternative has no demonstrated independent support after damage. Do not combine these gauges with S30 as an assembly. The [door inspection](gauges69.md) describes the two S64 witness files.

The [optional L46 design replay](REPLAY.md) constructs mirrored plates, stud positions, rings, keying and analytic equipment envelopes. The CAD replay uses only project construction primitives and three project-authored input BREP files. The shaft data and helper identities match the L45 project source. S64’s retained ledge and hanger match topology counts, areas, volumes and centroids. Neither a supplier model nor a source manual is included. The mock motor and brake envelopes confer no evidence of available hardware, certified friction torque or internal design.

The independent [in-memory rebuild](regen69.py) and [result](regen69native.txt) cover 113 support parts and 42 rotary parts. Reconstructed and imported parts are valid with ordered volumes within 0.005 mm³ and centroids within 0.001 mm. This checks model correspondence. Nearby-arm access, assembly safety, roof stiffness and dynamic fault behavior remain separate.

The four contact-area diagnostic samples total 28.03 g in the [separate slicing table](../L46/studies/l46/slices46.csv). They illustrate interface regions only. They are excluded from vehicle filament accounting. Neither print files nor machine output are provided.
