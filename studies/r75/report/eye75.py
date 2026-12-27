# SPDX-License-Identifier: MIT
"""Native L52 face audit. Treat every dimension as model geometry."""
import csv,sys,math
import cadquery as cq
from pathlib import Path
p=Path(sys.argv[1])
def read(name):
    with (p/(name+'.csv')).open() as f:return list(csv.DictReader(f))
model=cq.Shape.importBrep(str(p/'optics52.brep'))
order=read('step52')
items={r['part']:solid for r,solid in zip(order,model.Solids(),strict=True)}
assert len(items)==228
for row in order:
    s=items[row['part']]
    assert s.isValid() and abs(s.Volume()-float(row['mm3']))<1e-6
for r in read('edelta52'):
    assert abs(items[r['id']].Volume()-float(r['new_mm3']))<1e-6
assert len(read('edelta52'))==14
for n in (24,32):
    bulbs=[items['H9_GV_led_%s_%s'%(n,i)].Center()for i in range(n)]
    assert max(abs(c.x-138.07)for c in bulbs)<1e-6
    print(f'{n} iris elements, mean Y {sum(c.y for c in bulbs)/n:.2f}, mean Z {sum(c.z for c in bulbs)/n:.2f}')
assert len([k for k in items if 'IR_power_LED_' in k])==3
print('228 ordered valid components including 14 revisions, three separate indicators.')
for axis,pos in [('AZ',2),('EL',1)]:
    prefix='H9_GV_'+axis+'_'
    blocks=[]
    adverse=[]
    for sign in ('-1','1'):
        b=items[prefix+'bushing_'+sign]
        j=items[prefix+'journal_'+sign]
        bounds=b.BoundingBox()
        blocks.extend((bounds.zmin,bounds.zmax) if pos==2 else (bounds.ymin,bounds.ymax))
        assert abs(b.distance(j)-.035)<1e-6
        assert b.intersect(j).Volume()<1e-8
        for dx,second in ((.025,0),(.025,.025),(.04,0)):
            shifted=j.translate((dx,second,0) if pos==2 else (dx,0,second))
            overlap=b.intersect(shifted).Volume()
            assert (overlap>1e-7)==(math.hypot(dx,second)>.035)
            if second:adverse.append(overlap)
    span=max(blocks)-min(blocks)
    assert abs(span-{'AZ':92,'EL':111}[axis])<1e-5
    tol=(3.040-2.985)/2 - .008 - span/2*math.tan(math.radians(.01)) - .005
    margin=tol - (math.sqrt(2)-1)*.008
    print(f'{axis} {span:.0f} mm span. At 0.025 mm in both transverse axes smallest interference {min(adverse):.7f} mm3.')
    print(f'{axis} selected worst pair screen, 0.008 mm radial error {tol:.6f} mm. If per-axis {margin:.6f} mm.')
print('Any adverse drift, runout and uncertainty must fit the remaining gap. No optical or motion credit.')
