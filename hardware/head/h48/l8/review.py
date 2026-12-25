"""SPARK-1 head and S30 assembly. Static CAD only, in mm."""
import csv,hashlib,io,sys,zipfile
from pathlib import Path
import cadquery as cq
import numpy as np
D=Path(__file__).resolve().parent
ROOT=D.parents[3]
cq.Shape._bool_op.__defaults__=(False,)
if not __debug__: raise RuntimeError('Enable assertions')
def rows(f):
    with f.open()as s:return list(csv.DictReader(s))
def emit(f,data):
    with f.open('w',newline='')as s:
        w=csv.DictWriter(s,fieldnames=list(data[0]),lineterminator='\n')
        w.writeheader();w.writerows(data)
def check(f,digest):assert hashlib.sha256(f.read_bytes()).hexdigest()==digest,f
def solids(z,name):return cq.Shape.importBrep(io.BytesIO(z.read(name+'.brep'))).Solids()
def bb(q):
    b=q.BoundingBox()
    return np.array([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
def load():
    base=ROOT/'cad'; src=D/'native/C7B.zip'
    check(base/'parts.csv','a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50')
    check(base/'assembly.zip','ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc')
    check(src,'54aa30e19a6a482e8130e9a4d947024d43d628b8a648c4d77877c128c44a7867')
    with zipfile.ZipFile(base/'assembly.zip')as z:
        allbody={r['id']:(q,r) for q,r in zip(solids(z,'assembly'),rows(base/'parts.csv'),strict=True)}
    keep={k:v for k,v in allbody.items()if v[1]['revision']!='L3'}
    old={k:v for k,v in allbody.items()if k not in keep}
    with zipfile.ZipFile(src)as z:
        info=rows(D/'native/members.csv')
        assert [r['id']for r in info]==z.read('installed.txt').decode().splitlines()
        head={r['id']:(q,r)for q,r in zip(solids(z,'installed'),info,strict=True)}
    assert len(allbody)==2033 and len(keep)==1257 and len(head)==801 and not keep.keys()&head.keys()
    assert sum(r['module']=='07-head'for q,r in old.values())==664
    assert sum(r['module']=='08-shell'for q,r in old.values())==112
    assert sum(r['revision']=='F3'for q,r in keep.values())==16
    print('parked',len(allbody),'replace',len(old),'keep',len(keep),'append',len(head),'result',len(head)+len(keep),flush=True)
    return keep,head,old
def audit(out):
    out.mkdir(exist_ok=True,parents=True)
    a,b,old=load()
    box={};index=[]
    for i,(k,(q,r))in enumerate((a|b).items(),1):
        bounds=np.fromstring(r['bounds_mm'],sep=' ')
        measured=bb(q)
        assert np.abs(bounds-measured).max()<.05,k
        if k in b:
            assert q.isValid() and abs(q.Volume()-float(r['volume_mm3']))<.001,k
        box[k]=measured
        index.append(dict(position=i,id=k,source='L8'if k in b else'S30',source_row=i-len(a)if k in b else r['position'],bounds_mm=' '.join('%.6f'%x for x in measured)))
    emit(out/'positions.csv',index)
    # Native extents for broad phase. Common volume excludes tangencies.
    ab=np.asarray([box[k]for k in a]);ak=list(a);pairs=[]
    for k,(q,r)in b.items():
        v=box[k]
        near=(np.minimum(ab[:,3:],v[3:])-np.maximum(ab[:,:3],v[:3])).min(axis=1)>=-1.e-5
        for j in np.where(near)[0]:
            name=ak[j];x,t=a[name]
            common=sum(abs(p.Volume())for p in q.intersect(x).Solids())
            pairs.append(dict(head=k,body=name,revision=t['revision'],mm3=round(common,8),over_threshold=int(common>1e-5)))
    emit(out/'contacts.csv',pairs)
    print('pairs',len(a)*len(b),'narrow',len(pairs),'over 1e-5 mm3',sum(p['over_threshold']for p in pairs))
    print('max overlap',max(pairs,key=lambda m:m['mm3']))
    for group in ['ALL','P','F','D','R']:
        data=[r for q,r in b.values()if group=='ALL'or r['frame']==group]
        mass=sum(float(r['gram'])for r in data)
        if mass:print(group,len(data),'g',round(mass,6),'CG',*[round(sum(float(r['gram'])*q.Center().toTuple()[j]for q,r in b.values()if group=='ALL'or r['frame']==group)/mass,4)for j in range(3)])
    same=[k for k in b.keys()&old.keys()if np.abs(bb(old[k][0])-box[k]).max()<.01 and abs(old[k][0].Volume()-b[k][0].Volume())<.01]
    print('C7B and L3 matching ID, bounds and volume',len(same),'of',len(b))
    print('installed extent',np.min(list(box.values()),0)[:3],np.max(list(box.values()),0)[3:])
    print('highest IDs',sorted(((round(float(box[k][5]),3),k)for k in b),reverse=True)[:7])
    if '--brep'in sys.argv:
        cq.Compound.makeCompound([q for q,r in (a|b).values()]).exportBrep(str(out/'parked.brep'))
        assert len(cq.Shape.importBrep(str(out/'parked.brep')).Solids())==2058
    assert all(p['over_threshold']==0 for p in pairs)
    print('Neutral cross-boundary check only. No motion or physical qualification.')
if __name__=='__main__':
    if len(sys.argv)<2:raise SystemExit('Supply an output directory')
    audit(Path(sys.argv[1]))
