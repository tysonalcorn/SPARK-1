# S34 · Seated low-bay interface

**Held for redesign.** This subset combines the parked body with the [S33 frame input](../s33/README.md), [G35 cassette](../g35/README.md) and the [L10-F sensor delta](../../hardware/head/h48/l10/design/change.csv). Neither full neck replacement nor a roadworthy assembled vehicle is represented.

## What changes the service decision

- The [register](results/seated.csv) excludes the two superseded rear camera screws. Of 242,605 pairs involving the 121 changed cassette and sensor solids, 488 needed solid intersection tests. No positive overlap exceeded the modeled threshold. The nominal forward bound compares 35 moving parts with 2,021 fixed records. Eighty of 70,735 comparisons required solid tests. Tangency remains possible.
- The filled gate box in [cross.csv](results/cross.csv) interferes with each runner by 211.703 mm³. The [independent check](registered.py) separates the actual gate body, pad and two pilot projections. These tighter bounds clear in nominal straight travel. The 2.20 mm radius pilots in 2.28 mm radius holes clear at 0.079 mm lateral shift and interfere at 0.081 mm. A 0.10 mm shift produces about 0.305 mm³ overlap per runner. Require a common datum, controlled lead-in, positive retention and measured running fit.
- At 75 mm travel and neutral lateral position, 0.20° yaw clears the liner and 0.25° gives 11.436 mm³ interference. A 0.10 mm high support bed intrudes by 792 mm³. The G35 loss-of-bed screen leaves 777 unsupported samples. Add independent, anchored capture before either gate can be released. A 10 mm allowance around the positive-Y connector clashes with the drawbar by 3,540 mm³. Preserve safe isolation and verify actual pigtails, touch protection, plug handling and disconnected lead parking.
- Keep the gates secured and battery service restricted to future qualified workshop review. No installed battery, powered test or removal authorization. Separate approval would be needed for an inert, restrained full-mass test of interrupted strokes, alignment, wear and single-support loss. See the [electrical holds](../../hardware/electrical/survey34/protection.md).

## Reproduction

From the checkout root with the [study prerequisites](../README.md), run the saved interface study and independent geometry check. The earlier rectangular sweep remains in the original results so both the rejected envelope and its correction can be examined.

```sh
set -e
out="$(mktemp -d)"
python3 -B studies/s34/interface.py studies/s33/results studies/g35/results hardware/head/h48/l10/design "$out"
cmp "$out/seated.csv" studies/s34/results/seated.csv
cmp "$out/cross.csv" studies/s34/results/cross.csv
python3 -B studies/s34/registered.py
```
