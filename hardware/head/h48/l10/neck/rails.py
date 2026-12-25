"""Parked K10 neck delta over the L9 review. Dimensions in mm."""
from pathlib import Path
import sys, hashlib, zipfile
from itertools import product
import numpy as np

OUT = Path(__file__).resolve().parent
L9 = OUT.parents[1] / 'l9'
sys.path.insert(0, str(L9))
import model as m
import access
from model import cq, box, cz, bb, one, emit, rows
if not __debug__:
    raise RuntimeError("Keep assertions enabled")

def rail(s):
    # Both edge ribs are 4 mm wide. The end pads are full depth.
    slot=(cq.Workplane("XY",origin=(62,0,864)).rect(28,224)
          .extrude(12).edges("|Z").fillet(6).val())
    q=box(44,80,-146,146,865,875).cut(slot)
    for y in (-136,138):
        pilot=cz(5.30,875,879.25,62,y).fuse(cq.Solid.makeCone(5.30,5.05,.25,(62,y,879.25)))
        q=q.fuse(pilot)
        root=[e for e in q.Edges() if e.geomType()=='CIRCLE'
              and abs(e.Center().z-875)<1e-5 and abs(e.Center().y-y)<1e-5]
        assert len(root)==1
        q=q.fillet(.2,root)
        # Thread major diameter gauges with entry and exit relief.
        for x,r,h in [(62,4,879.5),(49,2.5,875)]:
            q=q.cut(cz(r,864,h+1,x,y),cq.Solid.makeCone(r,r+.35,.35,(x,y,h-.35)),
                    cq.Solid.makeCone(r+.25,r,.25,(x,y,865)))
    for x,y in [(62,125),(52,-125),(72,-125)]:
        q=q.cut(cz(2.85,864,876,x,y),cz(5,871.5,876,x,y))
    return one((q if s==1 else q.mirror("YZ")).clean())

def build():
    data={}
    meta=[]
    for s in (-1,1):
        key=f'K10_rail_{s}'
        data[key]=(rail(s),'42CrMo4 +QT',f'U24_neck{s}')
    m.pack(data,OUT/'K10.zip')
    keep,new=m.staged(L9/'cad')
    assert len(keep|new)==2098
    for k,(q,material,old) in data.items():
        assert np.max(abs(bb(q)-bb(keep[old])))<.001
        mass=q.Volume()*.00785
        ref=keep.pop(old).Volume()*.00270
        meta.append(dict(id=k,replaces=old,owner='frame',material=material,mm3=round(q.Volume(),6),
                         g=round(mass,6),prior_g=round(ref,6),change_g=round(mass-ref,6),
                         bounds_mm=' '.join('%.5f'%v for v in bb(q))))
    emit(OUT/'register.csv',meta)
    with zipfile.ZipFile(OUT/'K10.zip') as z:
        ids=z.read('parts.txt').decode().splitlines()
        assert ids==list(data)
        fitted=dict(zip(ids,m.solids(z,'parts'),strict=True))
    print('Rail mass and change, g',sum(r['g'] for r in meta),sum(r['change_g'] for r in meta))
    return keep,new|fitted

def full(keep,new):
    # Use L9's unchanged access and pair checks on substituted geometry in memory.
    original=access.staged
    try:
        access.staged=lambda src:(keep,new)
        access.run(L9/'cad',OUT)
    finally:
        access.staged=original
    old=rows(L9/'results/access.csv')
    fresh=rows(OUT/'access.csv')
    for a,b in zip(old,fresh,strict=True):
        assert all(a[j]==b[j] for j in ('case','found','expected','match'))
        assert abs(float(a['max_mm3'])-float(b['max_mm3']))<1e-4

def posts(parts):
    records=[]
    for s in (-1,1):
        k=f'K10_rail_{s}'
        for i,(x,y) in enumerate([(62,125),(62-10*s,-125),(62+10*s,-125)]):
            name=f'U24_neck{s}_M5x16_{i}'
            tool=cz(4,874.30,959.3,x*s,y)
            hits=[]
            for t in [k,name,'L_base']:
                v=access.common(parts[t],tool)
                records.append(dict(anchor=name,test='driver before head' if t!='L_base' else 'late driver negative',
                                    target=t,volume_mm3=round(v,6)))
                if v>1e-5:hits.append(t)
            assert hits==['L_base']
            for offset in (.12,.24,.40):
                v=access.common(parts[k],parts[name].translate((offset,0,0)))
                records.append(dict(anchor=name,test=f'offset_{offset}',target=k,volume_mm3=round(v,6)))
                assert (v>1e-5)==(offset>.35)
    emit(OUT/'anchors.csv',records)

def pilots(parts):
    records=[]
    for s,t in product((-1,1),repeat=2):
        x,y=62*s,138 if t>0 else -136
        boss=parts[f'K10_rail_{s}'].intersect(box(x-7,x+7,y-7,y+7,875,881))
        for d in (.12,.35,.55,1.10,1.65):
            for direction in [(1,0),(-1,0),(0,1),(0,-1)]:
                g=boss.translate((d*direction[0],d*direction[1],0))
                v=access.common(parts['L_base'],g)
                records.append(dict(x=x,y=y,offset=d,direction=str(direction),volume_mm3=round(v,7)))
                gap=(.45 if s<0 else .75) + (.80 if s<0 and t>0 and direction[1]!=0 else 0)
                assert (v>1e-5)==(d>gap),records[-1]
    emit(OUT/'pilots.csv',records)

def stand(parts,root):
    # Only the changed interface and its screws against separate public S32 rails.
    src=Path(root)/'studies/s32/results'
    tests=[]
    interface={k:q for k,q in parts.items() if k.startswith(('U24_neck','K10_rail_','N9_M','N9_shim'))}
    assert len(interface)==20
    for key,csv,dz,digest in [
        ('Display','register',0,'fd4a8feb52a90e45b5bd7c3c5e089b1b2d259268167027f800baf3eb326286a0'),
        ('Bench','short',-560,'c3960a7d83c5348f966090ea2ab041aa81b769ad839c11166daac168069a3b4a')]:
        path=src/(key+'.zip')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
        with zipfile.ZipFile(path) as z:
            assert z.read(csv+'.csv')==(src/(csv+'.csv')).read_bytes()
            standparts=dict(zip([r['id'] for r in rows(src/(csv+'.csv'))],m.solids(z,key),strict=True))
        for n,v in interface.items():
            g=v.translate((0,0,dz))
            for i in ('rail-62','rail62'):
                h=standparts[i]
                a,b=bb(g),bb(h)
                if a[0]*b[0]<0:continue
                vol=access.common(g,h)
                tests.append(dict(study=key,part=n,against=i,volume_mm3=round(vol,7),gap_mm=round(g.distance(h),5)))
                assert vol<1e-5
    assert len(tests)==40
    emit(OUT/'s32.csv',tests)

if __name__=='__main__':
    k,n=build()
    u=k|n
    posts(u)
    pilots(u)
    if len(sys.argv)>1:
        stand(u,sys.argv[1])
    full(k,n)
