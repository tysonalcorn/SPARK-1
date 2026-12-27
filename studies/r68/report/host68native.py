# SPDX-License-Identifier: MIT
"""Optional native readback of original S63-P and L45 comparisons. No hardware interfaces."""
from pathlib import Path
from zipfile import ZipFile
import hashlib,io,sys,gc
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
def shape(name,checksum):
    b=Path(name).read_bytes()
    assert hashlib.sha256(b).hexdigest()==checksum
    with ZipFile(io.BytesIO(b)) as z:
        names=z.read('order.txt').decode().splitlines()
        bodies=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    assert len(set(names))==len(names)==len(bodies)
    print(checksum,len(bodies),'ordered solids')
    return dict(zip(names,bodies))
def bounds(b):
    t=b.BoundingBox()
    return [t.xmin,t.ymin,t.zmin,t.xmax,t.ymax,t.zmax]
def vol(b,q):return sum(abs(x.Volume())for x in b.intersect(q).Solids())
base=None
for filename,sha in zip(sys.argv[1:],['3b36a52306abe9d99c05eda0a2c08c08996ba096f299ff05ab58edf9919337ff','a4b6da50603b2dafc4003c87f1005e555958c6b8835d1769bdcb8d218c910c8c','fc395f5fa85a8c4835e56c40a947225acc530622cd026d7a00b066dc254aa069'],strict=True):
    a=shape(filename,sha)
    d={k:bounds(t) for k,t in a.items()}
    envelope=[round(max(r[j+3] for r in d.values())-min(r[j]for r in d.values()),4)for j in range(3)]
    print('Parked overall XYZ span mm',envelope)
    keys=['D58_base','LB_housing','RB_housing','S48_housing','G28_E_gauge','G28_W_gauge','IO14_C1']
    assert all(a[k].isValid() for k in keys)
    if base is None:
        base=d
    else:
        print('vs S63-P retired, added, common IDs changed bounds > 0.01',len(set(base)-set(d)),len(set(d)-set(base)),sum(max(abs(i-j)for i,j in zip(d[k],base[k]))>.01 for k in set(base)&set(d)))
        assert sum(k.startswith('L45_block_')for k in d)==6
    assert all(max(abs(u-v)for u,v in zip(d[k],base[k]))<.01 for k in keys)
    assert all(k+'_saddle'+str(i)in d for k in ['RF','LF','RB','LB'] for i in (0,1))
    for side,sign in [('LB',1),('RB',-1)]:
        # Rearward 50 mm, lifted 5 mm, end of the motor encroaches 1.35 mm in the adverse pose.
        def common(y,t):
            return vol(a['D58_base'].translate((-50,sign*y,5)),a[side+'_housing'].translate((0,-sign*t,0)))
        w=[common(0,0),common(2,0),common(2,1.35)]
        assert max(w[:2])<1e-5 and w[-1]>150
        print(side,'rear 50 mm common volume in cubic mm, centered / +2 / +2 with adverse housing',*[round(q,3)for q in w])
    del a;gc.collect()
print('Local readback and stress witness only. No free-motion, assembly or retention claim.')

