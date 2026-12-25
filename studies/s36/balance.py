"""Uninstalled forward-bridge registration trial. Preserve frozen 2233 reference."""
from readback import *
import math
g=9.80665
ids=[k for k in names if any(k.startswith(tag)for tag in ('column_30_','hoopbolt_30_','washer_30_','nut_30_','sidepad_30_','bridge_30','padtop_30'))]
assert len(ids)==12
def addbox(x,X,y,Y,z,Z):
    return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def zrod(x,y,z,r,h):
    return cq.Solid.makeCylinder(r,h,(x,y,z))
def relief(X):
    # Replacement blank. Undo the old tabs before boring new ones.
    pan=body['pan36']
    for s in (-1,1):
        a,b=sorted([86*s,104*s])
        pan=pan.cut(addbox(17,43,a,b,230,240))
        a,b=sorted([84*s,103*s])
        pan=pan.fuse(addbox(X-12.7,X+12.7,a,b,232,238.35)).cut(zrod(X,s*94.5,230,3.3,12))
    return pan.clean()
def conflicts(q,candidates):
    box=np.array(dim(q));hits=[]
    for k,b in candidates.items():
        c=bounds[names.index(k)]if k in body and body[k]is b else np.array(dim(b))
        if np.max(np.maximum(box[:3]-c[3:],c[:3]-box[3:]))>=-1e-5:continue
        v=sum(abs(s.Volume())for s in q.intersect(b).Solids())
        if v>.00001:hits.append((k,round(v,4)))
    return hits
records=[]
checks=[]
for X in (30,108):
    packF=11.1*g*3
    for case in ('both','lost forward','lost rear'):
        if case=='both' and X>=39:
            front=packF*69/(X+30)
            rear=packF-front
            base=0.
        else:
            x=-30 if case=='lost forward'else X
            shoe=-90 if x<39 else 167
            base=packF*abs((39-x)/(x-shoe))
            front=packF+base if x==X else 0
            rear=packF+base-front
        demand=max(front,rear)
        stress=1.5*demand*189/(25.4*6.35**2)
        defl=demand*189**3/(48*69000*25.4*6.35**3/12)
        records.append(dict(Xforward=X,model=case,W_N=round(packF,3),forward_N=round(front,4),rear_N=round(rear,4),deck_N=round(base,4),MPa=round(stress,4),deflection_mm=round(defl,4),release=0))
    if X==30:continue
    revised={k:body[k].translate((X-30,0,0))for k in ids}
    revised['pan36']=relief(X)
    for k,q in revised.items():
        assert q.isValid()and len(q.Solids())==1
        issues=conflicts(q,{i:s for i,s in (body|revised).items()if i!=k})
        checks.append(dict(id=k,kind='fit',mm3_delta=round(q.Volume()-body[k].Volume(),4),clashes=len(issues),detail=str(issues),release=0))
    early=next(r for r in read(D/'states.csv')if r['stage']=='under nut')['considered'].split('|')
    upper=next(r for r in read(D/'states.csv')if r['stage']=='top bit')['considered'].split('|')
    for s in (-1,1):
        y=94.5*s
        for desc,q,options in [('nut',zrod(X,y,0,7.5,224.4).cut(zrod(X,y,212,3.5,19)),early),('top',zrod(X,y,404.35,6.5,245),upper)]:
            issues=conflicts(q,{k:revised.get(k,body[k])for k in options})
            checks.append(dict(id=str(s),kind=desc,mm3_delta='',clashes=len(issues),detail=str(issues),release=0))
    f=io.BytesIO()
    cq.Compound.makeCompound(list(revised.values())).exportBrep(f)
    with zipfile.ZipFile(D/'registration.zip','w')as z:
        z.writestr(zipfile.ZipInfo('replacement.brep',(2026,1,1,0,0,0)),f.getvalue(),compress_type=8)
        z.writestr(zipfile.ZipInfo('prior.txt',(2026,1,1,0,0,0)),'\n'.join(revised)+'\n',compress_type=8)
save('balance',records)
save('registration',checks)
print([k for k in checks if k['clashes']])
