"""Independent CAD study. Execute under report using sibling folders from inputs.csv."""
import csv,zipfile,io
from pathlib import Path
import cadquery as cq
s=Path('../S46/studies/s46')
e=Path('../EE47/hardware/electrical/ee47')
g=Path('../G46/studies/g46')
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def model(p):
    with zipfile.ZipFile(p)as z:
        ids=z.read('order.txt').decode().splitlines()
        solids=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
        assert len(ids)==len(set(ids))==len(solids)
        return dict(zip(ids,solids))
def bb(a):
    b=a.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def box(b):
    return cq.Solid.makeBox(*(b[i+3]-b[i] for i in range(3)),b[:3])
def near(a,b,pad=0):
    return all(a[i+3]>b[i]+pad and b[i+3]>a[i]+pad for i in range(3))
def common(p,q):
    return sum(abs(a.Volume()) for a in p.intersect(q).Solids())
def steplist(path):
    return cq.importers.importStep(str(path)).val().Solids()
def review():
    base,geo,d=[model(s/p) for p in ['results/S46-full.zip','split/S46-split.zip','split/electrical-alternate.zip']]
    assert [len(base),len(geo),len(d)]==[2035,2063,2077]
    assert set(geo)-set(d)=={'L_space','R_space'}
    updated=set(d)-set(geo)
    assert len(updated)==16
    print('Native',len(base),len(geo),len(d),'new from split',len(updated))
    W={r['key']:a for r,a in zip(rows(e/'tables/D_layout.csv'),steplist(e/'cad/D-overlay.step'),strict=True)if '_cover' not in r['key']}
    assert W.keys()==updated
    for r,t in zip(rows(s/'results/electrical-map.csv'),steplist(s/'split/electrical.step'),strict=True):
        for q in [W[r['id']],d[r['id']]]:
            assert t.isValid() and q.isValid() and max(abs(i-j)for i,j in zip(bb(t),bb(q)))<1e-4 and abs(t.Volume()-q.Volume())<.001
    print('16 EE47-D reservations match bounds and volume of S46 STEP and BREP')
    B={k:bb(a)for k,a in d.items()}
    def contacts(part,skip=(),targets=None):
        b=bb(part)
        hit={}
        for k in sorted(d if targets is None else targets):
            if k in skip or not near(b,B[k],1e-5):continue
            vol=common(part,d[k])
            if vol>.0001:hit[k]=round(vol,4)
        return hit
    for k in sorted(W):assert not contacts(W[k],[k]),k
    print('Seated 16 no common volume above 0.0001 mm3')
    allocations={r['part']:float(r['signed_kg']) for r in rows(s/'results/electrical-delta.csv')}
    borrowed={}
    for r,a in zip([r for r in rows(e/'tables/solids.csv')if r['case']=='A'],steplist(e/'cad/A.step'),strict=True):
        if r['key'] in allocations:
            assert abs(float(r['mm3'])-a.Volume())<.01
            borrowed[r['key']]=a
    print('Counterfactual A locations in mass only',len(borrowed),'kg',round(sum(allocations[k] for k in borrowed),4))
    allhits=[(k,j,vol)for k,a in sorted(borrowed.items())for j,vol in contacts(a).items()]
    print('Inherited gauge conflicts pairs/added/retained',len(allhits),len(set(k for k,j,v in allhits)),len(set(j for k,j,v in allhits)),sorted(allhits,key=lambda a:-a[2])[:9])
    for sign,l in [(1,'L'),(-1,'R')]:
        a=d[l+'loom'];ring=d[l+'gland']
        cases=[(dx,dz,common(a.translate((dx,0,dz)),ring))for dx,dz in [(0,0),(0,1),(0,1.01),(1,1),(0,2),(2,0),(2,2),(-2,-2)]]
        print(l,'gland x/z + overlap mm3',[(x,z,round(vol,5))for x,z,vol in cases])
        for k in (l+'gland',l+'guard'):
            print(k,'min distances',sorted((j,round(d[k].distance(d[j]),5))for j in d if j!=k and near(B[k],B[j],-5)))
        print(l,'offset all except mate',[(n,contacts(a.translate((0,0,n)),[l+'loom',l+'mates'])) for n in [-2,2]])
        for depth in [43,54]:
            tool=box([-204,94-depth,237,-176,94,255])
            print(l,'demate Y travel',depth,contacts(tool if sign==1 else tool.mirror('XZ')))
        trim={k for k in d if k.startswith('W9_'+l+'_')and k.endswith(('crown','flash','sweep'))}
        skip=trim|updated
        block=[l+q+'_1290'for q in 'af']
        bolts=sorted(k for k in d if k.startswith(l+'_post') and '_M4_'in k)
        for k in bolts:
            x,y,z=d[k].Center().toTuple()
            gauge=cq.Solid.makeCylinder(2.6,146,(x,y,207.8))
            print(k,'access',contacts(gauge,skip|{k}))
        for k in block:
            b=list(B[k]);b[5]+=106
            print(k,'up 106',contacts(box(b),skip|{k}))
            b[2]+=106;b[4 if sign==1 else 1]+=sign*350
            print(k,'then out 350',contacts(box(b),skip|{k}))
        skip=skip|set(block)|set(bolts)|{l+'_tray'}
        b=list(B[l+'_tray']);b[4 if sign==1 else 1]+=sign*350
        print(l,'empty tray clear box',contacts(box(b),skip))
if __name__=='__main__':review()
