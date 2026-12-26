"""Screen OEM keep-outs against S42 subassembly solids. No fabrication or rated seating."""
from mobility import save,R
from pathlib import Path
import hashlib,csv,zipfile,io,sys
from itertools import product
import cadquery as cq
import numpy as np
from functools import lru_cache
cq.Shape._bool_op.__defaults__=(False,)
src=Path(sys.argv[1])
pin={'front.csv':'d7e83030270dad67e8c86051e1033ef9634abf1e31e5cc61413ad4ce183a5ea5',
'front.zip':'6093c1c71fe915f6a4a8bbcc46465492dafad0dbc6831eae2b090680b8ea438c',
'back.csv':'dbc8e67bc00a78aad435ace430a06b1c77c2d14cdadb3186315007f9c47f8ed8',
'back.zip':'0c156296fa69dc2f502c9dedbe21319d7d8cb93c6a5ac1d7a90983a5831c089d',
'balance.csv':'2af12494c19bf37e8119543361fde0c04351fd3b8c06e9110d6991b1d93a3fb9'}
for k,v in pin.items():assert hashlib.sha256((src/k).read_bytes()).hexdigest()==v,k
@lru_cache(None)
def bb(v):
    b=v.BoundingBox()
    return np.array([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
def read(name):
    with zipfile.ZipFile(src/(name+'.zip'))as z:
        v=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    with (src/(name+'.csv')).open()as f:t=list(csv.DictReader(f))
    assert len(t)==len(v)==281
    for row,obj in zip(t,v):
        assert max(abs(bb(obj)-list(map(float,row['bounds'].split()))))<.002
    return {row['id']:obj for row,obj in zip(t,v)if row['group']!='bench envelope'}
def box(x,X,y,Y,z,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def test(label,case,p,q,records):
    for k,a in p.items():
        b=bb(a)
        hit=[];s=0
        for i,v in q.items():
            if k==i or any(b[u+3]<=bb(v)[u]+1e-6 or b[u]>=bb(v)[u+3]-1e-6 for u in range(3)):continue
            s+=1
            common=sum(abs(c.Volume())for c in a.intersect(v).Solids())
            if common>1e-5:hit.append(i+'='+str(round(common,4)))
        records.append(dict(scope=label,case=case,id=k,total=len(q)-int(k in q),booleans=s,hits=len(hit),contacts=' '.join(hit)))
def visible(a):return {k:v for k,v in a.items()if '_218_'not in k and not k.endswith('_218')}
def setup(p,delta):
    # Post ends cut only in digital screen. Holes and shoulders cannot carry their prior ratings.
    q=visible(p)
    short={k:v.intersect(box(-90,90,-155,155,424,880))for k,v in q.items()if k.startswith('post')}
    fixed={k:v for k,v in q.items()if '_855_' in k or k.endswith('_855')}
    lifted={k:v.translate((0,0,delta)) for k,v in q.items()if k not in short and k not in fixed}
    assert (len(short),len(fixed),len(lifted))==(4,44,168)
    return short,fixed,lifted
def reserve():
    return dict(deck=box(-295,295,-279.5,279.5,0,411),pad=box(-165,165,-145,145,411,424))
def tools():
    # axial post fasteners, side access and vertical driving reach kept independent of actual bolt geometry
    t={}
    for x,y in product((-62,62),(-125,125)):
        t['end'+str((x,y))]=cq.Solid.makeCylinder(8,100,(x,y,324))
    for x,y in product((-140,140),(-104,0,104)):
        t['rail'+str((x,y))]=cq.Solid.makeCylinder(12,175,(x,y,424))
    return t
a=read('front');b=read('back')
assert len(a)==len(b)==260
if __name__=='__main__':
    checks=[];rows=[];summary=[]
    for side,p in [('front',a),('back',b)]:
        test('body only',side,p,dict(deck=reserve()['deck']),checks)
        test('unchanged +216',side,{k:v.translate((0,0,216))for k,v in p.items()},reserve(),checks)
        for delta in (0,35,36.7,37,45,60,75,85):
            short,fixed,lifted=setup(p,delta)
            checked=short|fixed|reserve()
            # Only newly introduced pairings. Check middle-to-upper and lower deck. Do not use gross post stock for new hole fit.
            test('moved group',side+' '+str(delta),lifted,fixed|reserve(),rows)
            r=rows[-len(lifted):]
            summary.append(dict(side=side,dz=delta,new_low=min(bb(v)[2]for v in lifted.values()),deck_margin=min(bb(v)[2]for v in lifted.values())-424,
                 new_high=max(bb(v)[5]for v in lifted.values()),upper_low=min(bb(v)[2]for v in fixed.values()),
                 upper_vertical=min(bb(v)[2]for v in fixed.values())-max(bb(v)[5]for v in lifted.values()),
                 pairs=sum(v['hits']for v in r)))
            if delta==45:
                env=short|fixed|lifted
                assert len(env)==216
                test('post interfaces',side,lifted,short,checks)
                test('late deck tools',side,tools(),env|reserve(),checks)
                test('early rail tools',side,{k:v for k,v in tools().items()if k.startswith('rail')},short|fixed|reserve(),checks)
                for t in [0,3,6]:
                    for x in [-140,140]:
                        s=cq.Solid.makeCylinder(12,175,(x,-104,424))
                        test('late rail robustness',side+' '+str(t),{str((x,y)):s.translate((0,104+y,t))for y in(-104,104)},env,checks)
                for k,v in env.items():
                    if k not in short:continue
                    assert v.isValid() and len(v.Solids())==1
                    assert abs(bb(v)[5]-bb(v)[2]-441)<.01
    print(summary,flush=True)
    save('moved-checks',rows);save('fits',summary);save('tools',checks)
