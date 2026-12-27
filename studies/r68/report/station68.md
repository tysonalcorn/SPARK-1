<!-- SPDX-License-Identifier: MIT -->
# R68 · S63-P station review

**Keep service and motion on hold.** Replay the revised locator version with `python3 -B station68.py PATH_TO_S63_OUT`. The script uses `Pmass.csv`, `Ptol.csv`, `withdraw.csv`, `reserve.csv` and `pulse.csv`. The earlier station's removal path does not establish access on this revision.

## Service

All 16 short 46 mm tool gauges clear. Eight of 16 long 155 mm approaches hit the battery or pan. The 56 nominal downward samples clear, but the −1.5° case strikes shields in 36 of 56 samples. An open underside, independent support before unbolting, actual tool and hand clearance, disconnected cable parking and controlled extraction remain necessary.

The 78 mm locator spacing and 0.054 mm modeled transverse allowance permit only 0.03967° clock error with the first location centered. Axial slot relief does not cure transverse drift. Of 486 tolerance combinations, 324 exceed that allowance and 18 consume the assumed 9.5 mm screw depth, worst by 0.154 mm. These counts can overlap. Require the supplier's actual pin shoulder, relief, hole and thread limits, controlled screw protrusion and measured assembled fit before crediting the joint.

## Stopping and contact loss

The passive 2 Nm single free-wheel pulse settles within one second in 256/256 modeled cases on a 2% grade, with up to 3.15° yaw. This is a different criterion from a straight 0.05g stop. With zero commanded yaw, 75 mm radius and a 1.5 effort factor, **0/144** free-wheel cases per grade meet that target at 2 Nm. Without that cap, grip permits 123/144 at 2% and 108/144 at 5%. Peak surviving same-side demand among feasible samples is 6.28 and 8.97 Nm respectively. Complete arm-side brake loss leaves 0/256 pulse cases settled at even 10 Nm per remaining wheel.

The reserve model combines 130.172 kg sizing mass with parked horizontal CG and 348 mm height. Its hold rows retain the 0.05g stopping transfer. For right-front detachment at 2%, support falls from 4/36 modeled rows to 2/36 with grade alone. Using the sizing CG consistently in that static sensitivity gives **0/36**, 8.32–86.64 mm outside the surviving diagonal. The 36 rows include repeated grip variants. This does not establish the actual loaded stowed CG. Obtain that distribution, separate post-stop hold from deceleration, and establish independent load capture and bilateral brake response under loss before considering motion. No hardware validation.
