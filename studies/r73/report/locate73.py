# SPDX-License-Identifier: MIT
"""G72 actual round and slotted seat. CadQuery. Pass G72 results.
Kinco 3110700186 V2.2 sheet 1. 78 +/-0.1 between columns, bores 6 +0.02/-0 mm."""
from pathlib import Path
import sys,csv,math
import cadquery as cq

def parts(stem):
    base=Path(sys.argv[1])/stem
    shapes=cq.importers.importStep(str(base.with_suffix('.step'))).solids().vals()
    with base.with_suffix('.csv').open() as f:
        return {r['id']:q for r,q in zip(csv.DictReader(f),shapes,strict=True)}
data=parts('corner')
angle=parts('joined')['RF_joined']
p,q=[data['RF_pin'+str(i)] for i in range(2)]
assert abs(p.Center().x-137)<1e-6 and abs(q.Center().x-215)<1e-6
assert all(abs(b.BoundingBox().xlen-5.995)<1e-6 for b in (p,q))
def clear(body):
    return abs(body.intersect(angle).Volume())<1.e-6
# Position one pin exactly. Move the other with an imposed housing pitch change.
for sign in (-1,1):
    for pin,limit in [(p,.0275),(q,.2675)]:
        assert clear(pin.translate((sign*(limit-.0005),0,0)))
        assert not clear(pin.translate((sign*(limit+.0005),0,0)))
    assert clear(q.translate((sign*.1,0,0))) and not clear(p.translate((sign*.1,0,0)))
print('Round ±0.0275 and relieved ±0.2675 mm X travel bracketed to 0.0005 mm. Slot accepts ±0.1 mm pitch change if the first pin is centered.')
# With pins following the motor, rotation about the pair midpoint creates opposite Z offsets.
for phi in (.04,.05):
    hits=sum(not clear(pin.rotate((176,0,75),(176,1,75),phi)) for pin in (p,q))
    assert hits==(2 if phi==.05 else 0)
    print('%.2f deg relative rotation at pair midpoint. Seated-pin conflicts %d/2.'%(phi,hits))
# Even allowing both pins to float independently, each pin needs overlapping discs
# across the slot in Z. Translation cancels from the difference of the two errors.
for bore in [6.,6.02]:
    total=(6.05-5.995)+(bore-5.995)
    limit=math.degrees(math.asin(total/78))
    assert limit<.06
    print('Housing %.3f mm. Upper bound for residual clocking error %.5f deg even with both pins floating.'%(bore,limit))
print('Independent errors from nominal registration only. No thread, lead, retention or preload credit.')
