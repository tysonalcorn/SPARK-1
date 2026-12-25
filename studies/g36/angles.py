"""Cross-check the real pilot alignment and tilted handoff against local station solids."""
import csv
import zipfile
import io
import sys
from pathlib import Path
from math import asin,degrees
src=Path(sys.argv[1])
out=Path(sys.argv[2])
sys.path.insert(0,str(src))
from core35 import cq,Scene,save,collision
with zipfile.ZipFile(out/'station.zip')as z:
    regs=[r for r in csv.DictReader(z.read('station.csv').decode().splitlines())if r['view']=='at_dock']
    objs=cq.Shape.importBrep(io.BytesIO(z.read('at_dock.brep'))).Solids()
    p={r['id']:q for r,q in zip(regs,objs,strict=True)}
rows=[]
for n in 'LR':
    gate,rail=p['gate_'+n],p['runner_'+n]
    for bias in [0,.05,.079,.080,.081,.1,.2]:
        for d in [0,1,3,4]:
            v=collision(gate.translate((d,bias,0)),rail)
            rows.append(dict(side=n,advance=d,bias=bias,mm3=round(v,8),blocked=int(v>1e-6),release=0))
save(out/'pilot.csv',rows)
m={r['id']for r in csv.DictReader((src/'results/carrier.csv').read_text().splitlines())
            if r['scope'] in ('swap','shop')and r['id']!='support'}
assert len(m)==35
rows=[]
for dz in [.3,.5,.6]:
    fixed={k:q for k,q in p.items()if k not in m and not k.startswith(('gate','stop_front'))}
    if dz>.3:
        fixed={k:q.translate((0,0,.5-dz)) if k.startswith(('cage','datum_C')) else q
               for k,q in fixed.items() if not k.startswith(('datum_A','bed_'))}
    world=Scene(fixed)
    for d in [0,13,35,75,115,140,149,150,151,152,153,154,185,405]:
        rear=d-115
        x=max(34,rear)
        h=min(dz,(x-34)*.9/4)
        angle=degrees(asin((dz-h)/(135+d-x)))
        pairs={}
        for k in sorted(m):
            q=p[k].translate((d,0,-h)).rotate((x,0,249-h),(x,1,249-h),angle)
            for item,v in world.hits(q).items():pairs[k+'@'+item]=v
        rows.append(dict(dx=d,backup=int(dz>.3),drop=dz,degrees=round(angle,8),moving=len(m),against=len(fixed),
                         conflicts=len(pairs),mm3=round(sum(pairs.values()),8),parts=' '.join(pairs),release=0))
save(out/'pitch.csv',rows)
print('poses',len(rows),'conflicts',sum(r['conflicts']for r in rows))
