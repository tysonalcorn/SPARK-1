# R70 · S65 lever witness

**The capture model is the alignment witness.** Its SHA-256 is `17d670f18506ca346bd3c0ceb00c1e7efde308cc3b5a6f1baa3b214c24d2e269`. Run `python3 -B witness70.py DIRECTORY` with the file in that directory or its `exchange` child. Tested with CadQuery 2.7.0. No other CAD or replay inputs required.

## What changed

S64’s rigid hand intersected its inclined Ø25 mm lever by roughly 64.48 mm³ per jaw. S65 instead poses a yawing, rolling tool at +60° yaw and +30° roll, with split liners aligned to a synthetic Ø25 × 120 mm lever. These are different poses. The new centered fit has **0.50 mm radial clearance**, so this snapshot establishes neither preload nor handle control. It omits the arm, door, return motion and actuation.

- **Alignment.** The 20 mm long, Ø26 mm liner bore first touches the centered lever at 2.7783° relative tilt about local X. At the edge the bar reaches 12.5 / cos(a) + 10 tan(a) mm. Reimport gives 0.000561 mm³ total liner interference at 2.8°, below the study’s 0.001 mm³ reporting threshold. At 3° it reaches 0.171785 mm³. A separate 1 mm local X shift gives 77.3126 mm³. These rigid intersections cannot establish tolerance or contact force.
- **Access.** With the handle absent, the Ø16 × 85 mm roll-lock tool envelope clears the carrier before insert installation. Afterwards it hits both slides, both liners, both spring reservations and the frame. Real tooling, fastener capture, compliance and controlled release remain open.

## Source review

The included S65 MIT sources `tool.py` and `core.py` build and pose the carrier, insert and lever with project primitives. The sole inherited plate matches S64 `grip25.step` solid 6 after two Ø4.5 mm bores through 5.6 mm. A separate local comparison found zero remaining solid volume in either subtraction. The portable replay checks the resulting volume.

The 15,941 ASCII STEP records reimported as 31 valid planar or cylindrical solids. Inspection found generic exporter metadata and a timestamp, with no apparent personal details, external references, attachments, executable content or supplier models. This supports attribution without independently establishing title. The other three standalone poses were separately checked against their construction sources. Source archives, complete vehicle and supplier material are excluded. No fabrication or operation approval.
