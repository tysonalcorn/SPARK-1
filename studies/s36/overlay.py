"""Separate EE36 accommodation checks on the S36 model. No electrical release."""
from readback import *
import itertools
with zipfile.ZipFile(D/'leads.zip')as z:
    tails=cq.Shape.importBrep(io.BytesIO(z.read('leads.brep'))).Solids()
def b(x,y,z,dx,dy,dz):
    return cq.Solid.makeBox(dx,dy,dz,(x,y,z))
gauges={'tray':b(-89,-108,457,122,216,2),'controller':b(-79,-106,459,102,212,55),
    'aft':b(-119,-90,459,40,180,50),'front':b(23,-90,459,25,180,50),
    'SB50':b(203.45,-65.65,328,35.1,131.3,15.9),'PP45':b(212.6,-45.6,288,16.8,91.2,8.4)}
extra={'height60':b(-79,-106,459,102,212,60),'rear_extraction':b(-339,-108,457,372,216,57),
    'lateral30':b(203.45,-70.65,328,35.1,141.3,15.9)}
res=[]
def run(k,s,ref,mode):
    a=np.array(dim(s))
    failures=[]
    near=[]
    for i,q in ref.items():
        if i in ('E25_UA','N40_keepout'):continue
        if k=='rear_extraction'and i in ('J11_SL_panel','J11_SR_panel'):continue
        c=np.array(dim(q))if i not in body else bounds[names.index(i)]
        if np.max(np.maximum(a[:3]-c[3:],c[:3]-a[3:]))>=-1e-5:continue
        near.append(i)
        v=sum(abs(t.Volume())for t in s.intersect(q).Solids())
        if v>.00001:failures.append((i,round(v,6)))
    res.append(dict(key=k,against=mode,booleans=len(near),hits=len(failures),detail=str(failures),release=0))
for k,s in (gauges|extra).items():run(k,s,body,'parked except UA and terminal keepout')
for k,s in gauges.items():run(k,s,{i:q for i,q in gauges.items()if k!=i},'other overlay gauges')
for j,q in enumerate(tails):run('tail'+str(j),q,gauges,'other overlay gauges')
save('integration',res)
save('overlay',[dict(name=k,bounds=' '.join('%.4f'%v for v in dim(s)),release=0)for k,s in gauges.items()])
f=io.BytesIO()
cq.Compound.makeCompound(list(gauges.values())).exportBrep(f)
with zipfile.ZipFile(D/'overlay.zip','w')as z:z.writestr(zipfile.ZipInfo('overlay.brep',(2026,1,1,0,0,0)),f.getvalue(),compress_type=8)
print([(r['key'],r['hits']) for r in res])
