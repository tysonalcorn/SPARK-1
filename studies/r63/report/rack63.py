# SPDX-License-Identifier: MIT
"""Optional STEP vs native custom chassis. Independent poses only, not fit certification."""
from pathlib import Path
import cadquery as cq
import hashlib,io,csv,sys,zipfile
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
def box(s):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(s.wrapped,b,False,False);return b.Get()
def table(n):return list(csv.DictReader((e/'tables'/(n+'.csv')).open()))
def cad(f):
 print(f.name,hashlib.sha256(f.read_bytes()).hexdigest())
 with zipfile.ZipFile(f)as z:
    return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
s,e=map(Path,sys.argv[1:])
K=cad(s/'S58-R.zip')
T={r['id']for r in table('primary_retire')}
print('D2 before',len(K),'retirement rule',len(T),'matched',len(T&K.keys()),'absent',sorted(T-K.keys())[:8])
V={k:box(t)for k,t in K.items() if k not in T}
def hit(label,g,ignore=set()):
 out=[];n=0
 for k,t in g.items():
    a=box(t)
    for j,b in V.items():
        if j in ignore:continue
        if min(min(a[i+3],b[i+3])-max(a[i],b[i]) for i in range(3))<=.00001:continue
        n+=1
        q=t.intersect(K[j]).Volume()
        if q>.0001:out.append((k,j,q))
 print(label,len(g),'gauges',n,'narrow pairs',len(out),'clashes',round(sum(u[2]for u in out),2),'mm3',sorted((a,b)for a,b,_ in out)[:5])
def step(n):
 f=e/(n+'.step')
 print(f.name,hashlib.sha256(f.read_bytes()).hexdigest())
 obj=cq.importers.importStep(str(f)).val().Solids()
 q={}
 for r in table(n):
    m=tuple(map(float,r['bounds'].split()))
    matches=[t for t in obj if max(abs(a-b)for a,b in zip(box(t),m))<.001]
    assert len(matches)==1 and matches[0].isValid(),(r['id'],len(matches))
    t=matches[0];obj.remove(t)
    assert abs(t.Volume()-float(r['volume']))<.0004
    q[r['id']]=t
 assert not obj
 return q
P=step('primary');assert len(P)==30 and 'EE62_rail' in P;hit('direct',P)
for dz in (10,30,70):
 hit('lift'+str(dz),{k:t.translate((0,0,dz)) for k,t in P.items()if k in ['D24','U24','U5','EE62_rail','supportD24','supportU24','supportU5']})
tools={str((x,u,v)):cq.Solid.makeCylinder(4.2,130,(x+u,226+v,401.3))for x in [-90,-31]for u in (-22,22)for v in (-30,30)}
hit('closed',tools)
hit('early',tools,{k for k in K if k.startswith(('EE55_deck','tower_','EE55_angle','D_racktop'))})
deep={k:t for n in ('bay','leads') for k,t in step(n).items() if k.startswith(('front','rear'))}
hit('deep discarded',deep)
hit('dual as drawn',step('dual'))
print('No shift to align old hosts. No combined mass or withdrawal credit. Positive common volume > 0.0001 mm3.')

