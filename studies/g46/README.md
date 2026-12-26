# SPARK-1 · G46 mechanical decision

**Keep the two-plane wheel carrier and 90 mm shoulder as digital studies. The robot stays parked.** The new split power arrangement places real battery sizes inside the existing width. It changes the shape above each wheel and adds substantial upper-pod mass. The power, access, restraint and impact tests below rule out adopting it for a build today.

![Mechanical fit study with closed shoulder, outboard battery comparison, guard capture, and closed curved jaws](results/G46.png)

The upper body keeps the long arm, rounded shoulder, usable notched tray, eye and mast. Height is **1,219.2 mm to the antenna tip**. The previous crown hardware datum is 1,141.35 mm. Dimensions are millimetres, Z up, X forward, arm at negative Y. Projected colors are illustrative. The large view uses real CAD surfaces in the 2,039-body option. The removable battery saddles appear separately on the right. They require different pod tops. The gripper belongs to the ordinary object trial, with a separate tethered connector insert.

| Decision | Principal evidence | What still blocks use |
|---|---|---|
| Develop the carrier on a workshop fixture only | [Wheel comparison](drive.md) gives 54 chassis comparisons clear and +23.73 mm worst static projected margin after losing a corner under bounded assumptions | A hard catch, unverified mount stiffness and loss of a brake line can all exceed the available margins |
| Keep shoulder conversion separate | [Arm](arm.md) documents 40 staged tools, 131 installed comparisons clear, +0.711 kg | Speed, lead exit, capture, bearing moment and thermal ratings remain open |
| Retain split covers for handling review | [Guard and assembly](assembly.md) uses a pair of service tabs before releasing each sector | A 0.5 mm offset still binds two quadrants. No rated fixture or lifted head |
| Keep the 3 h case separate from full survey | [Power and battery structure](energy.md) compares an actual series battery family with the EE46A H20 payload system | Neither a calibrated energy model nor an approved installation. Four warm hours and the third survey leg exceed limits at the low voltage screen |

### What is integrated

The common [S46 working snapshot](input/S46-full.zip) carries the revised wheel panels, curved G46 jaws, guard strips, H20 clearance study, and **final L24 rotor**. It came from the exact assembly with digest in [replay](replay.md). The [installed 90 mm alternative](results/option.brep) and [ordered index](results/option.csv) replace 40 items with 44. The lower power assembly remains a mutually exclusive fit trial. Do not add the study or the previous parked caster body to this model.

The EE46A 103.013 kg comparison includes an unassigned 20 kg drive bay, four 5 kg wheel reservations and retained floor contingency. Corrections in the [mass ledger](results/alloc.csv) add 0.28041 kg of body change including jaws, 0.05802 kg in four guard leaves and 0.003685 kg for the final shaft. This preserves the R49 rotor-only 103.017 kg and alternate motor-only 103.447 kg before all the new mounts. The 80 mm study becomes 103.355 kg. The 90 mm alternative becomes **104.066 kg** with a 500 g challenge object at the parked pose. CG is (8.63, −25.64, 343.84) under the existing bay placeholder. Retaining 0.929 kg for unresolved head items and 0.20 kg for remote electronics follows the schedule comparison. Retain the unresolved 128.15 g duplicate brake hub as a conservative mass sensitivity. L24’s static 4 N·m park reference cannot arrest the 19.77 N·m shock case.

[Final positions](results/final_mass.csv) carry parked adapter mass-centres into other poses as a first moment approximation. The static review adds 24 mm horizontal uncertainty and 4 mm in height. The next independent audit must rotate the new channel, establish exact dynamic mass centres, and replace reserved drive masses with actual itemized hardware. The 110 kg comparison is a design screen.

### Boundaries

Original work for SPARK-1 under MIT. Source links document component properties. No supplier CAD, drawings or third-party firmware are included. No change to the canonical BOM. [Excluded alternatives](delta.csv) have dated US references where available. No part is released for order, fabrication, physical testing, electrical connection, building access, charging or motion. All test results are digital. [Replay and review](replay.md) specifies the independent checks needed.
