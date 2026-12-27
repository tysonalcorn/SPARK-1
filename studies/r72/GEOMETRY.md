# R72 · Seven local CAD comparisons

**Inspection only.** All lengths are millimeters. These are loose ASCII STEP files in their project coordinates. Each represents an alternative, subassembly or diagnostic gauge. The counts below are occurrences across views. Never assemble the seven files together or use them as a parts order. The parked vehicle on main is unchanged.

| Geometry | Solids | What to inspect | Replay |
|---|---:|---|---|
| [G71 corrected bare web](G71/studies/g71/results/web.step) | 3 | Leave the key on the shaft. The rim has a through slot but no manufactured bore clearance. The earlier complete bogie still uses the trapped web. | [Key](report/key72.py) |
| [G71 pivot and receiver](G71/studies/g71/results/receiver.step) | 81 | Roll ±2° and vary the pivot offset. Only 0.0124 mm remains after 0.25 mm. Test the blocked driver and rigid ring separately. | [Pivot](report/pivot72.py) |
| [S67 roller](S67/studies/s67/exchange/tip_roller.step) | 9 | Check the wrist plate near −50°. This tool gives up pull and grip. | [Door](report/door72.py) |
| [S67 contact gauge](S67/studies/s67/exchange/tip_contact.step) | 11 | Ten assembly parts and one diagnostic gauge. The delayed bar return challenge overlaps about 1 mm at 92 ms. | [Door](report/door72.py) |
| [EE72 auxiliary tray](EE72/hardware/electrical/ee72/cold.step) | 10 | Translate 190 mm with independent external support assumed. Apply yaw and roll as separate sensitivity cases. | [Tray](report/pack72.py) |
| [EE72 receiver](EE72/hardware/electrical/ee72/support.step) | 21 | The guide reacts before the presumed backup skid during a runner-loss roll. No strength or arrest credit. | [Tray](report/pack72.py) |
| [L49 brake and yoke](L49/studies/l49/side49.step) | 58 | Inspect catch travel, center distance and the small pulley overhang. Belt teeth, purchased items and fasteners are analytical gauges. | [Catch](report/catch72.py) |

## Reproduction

The checks used Python 3.12.16 with assertions enabled, SciPy 1.17.0, NumPy 2.3.5 and cadquery-ocp 7.8.1.1.post1. From this directory, run `python3 -B report/check.py` for 13 arithmetic checks and exact digest checks on all 54 selected archive inputs. Use `python3 -B report/check.py --sill --native` for 19 checks in all, including the SciPy linear program and five CadQuery checks. The geometry checks used CadQuery 2.7.0. Exact numeric output comparisons can be sensitive to solver versions. Inspect the named scripts and their paired text outputs for residuals and assumptions. All checks are offline and control no equipment.

The integrated host is outside this subset. The portable tests reproduce selected local intersections and calculations using the archived evidence. They cannot re-establish every complete-body collision or absence of collision. The original study package digests and per-file map are in [sources.csv](sources.csv) and [scope.csv](scope.csv). A prior path in the map identifies shared bytes on an earlier research tree. No older installation files are needed by these replays.
