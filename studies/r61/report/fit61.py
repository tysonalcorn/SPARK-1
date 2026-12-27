"""R61. Standard replay from EE59 tables. Optional S55 native host cross-check."""
import argparse, csv, hashlib, io, itertools, math, zipfile
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("tables",type=Path)
p.add_argument("--cad",type=Path,help="S55.zip beside S55 body.csv, also requires EE59 rear59.step")
args=p.parse_args()
def rows(k):
    with (args.tables/(k+'.csv')).open() as f:
        return list(csv.DictReader(f))
def vals(s):return tuple(map(float,s.split()))
env={(r['rail'],r['kind']):vals(r['bounds']) for r in rows('envelopes')}
docks={r['check']:r for r in rows('docktests')}
rear={r['id']:vals(r['bounds']) for r in rows('rear59')}
def names(k):return set(docks[k]['blocked'].split('|'))-{''}
for side in 'DU':
    box=env[side,'hypothesis']
    dims=tuple(box[i+3]-box[i] for i in range(3))
    assert not any(all(a<=b for a,b in zip(d,dims))for d in itertools.permutations((330,80,230)))
    tag='tower_'+side
    load,seated=names(tag+'_pull'),names(tag+'core')
    print(side,'empty L',math.prod(dims)/1e6,'tower seated, pull, added unique',len(seated),len(load),len(load-seated))
    print('  added',', '.join(sorted(load-seated)))
def counts(d):return [1+math.ceil((w-u)/10) for u,w in zip(d,(630,629.7,385))]
for name in ['V092_and_RRC','V092_air']:
    a=[r for r in rows('coverage') if r['pack']==name and r['z_max']=='485']
    for r in a:
        n=counts(vals(r['dimensions']))
        assert int(r['cells'])==(math.prod(n) if min(n)>0 else 0)
    print(name,'grid centers and unresolved',sum(int(r['cells']) for r in a),sum(int(r['unresolved']) for r in a))
a=rows('station')
good=[r for r in a if float(r['gap'])<=20 and math.hypot(float(r['dy']),float(r['dz']))<=20]
print('nominal station offsets within scalar limits',len(good),'of',len(a))
print('strict interior',sum(float(r['gap'])<20 and float(r['offset'])<20 for r in good))
print('primary contact gap mm',rear['WPP'][0]-rear['sink_rear_budget'][3])
print('reported clear tools',sum(not names(k) for k in docks if k.startswith('tool_')),'panel routes blocked',sum(bool(names(k))for k in docks if k.startswith('panel_')))
print('lower columns blocked',sorted(k for k in docks if k.startswith('column_') and names(k)))
print('No physical fit, mounting or charging release.')
def direct(src):
    import cadquery as cq
    import numpy as np
    cq.Shape._bool_op.__defaults__=(False,)
    assert hashlib.sha256(src.read_bytes()).hexdigest()=='92c4a1561600693c2ccecd4d2abf2256331628766967460470d4a255ca75a4cd'
    meta=src.with_name('body.csv')
    assert hashlib.sha256(meta.read_bytes()).hexdigest()=='b8dd97ce2767cc1d0209725b7eb689291fbd5211bb0157d27003a8f97a798e92'
    with meta.open() as f:
        bounds={t['id']:tuple(float(t[k]) for k in 'x0 y0 z0 x1 y1 z1'.split()) for t in csv.DictReader(f)}
    a=zipfile.ZipFile(src)
    ids=a.read('order.txt').decode().splitlines()
    host=dict(zip(ids,cq.Shape.importBrep(io.BytesIO(a.read('assembly.brep'))).Solids(),strict=True))
    kit=dict(zip(rear,cq.importers.importStep(str(args.tables.parent/'rear59.step')).val().Solids(),strict=True))
    assert set(host)==set(bounds) and len(host)==2471
    print('Separate receiver IDs from chassis',sorted(host.keys()&kit.keys()))
    points=[]
    omitted=0
    for s in host.values():
        P=np.asarray([v.toTuple()for v in s.Vertices()])
        if not len(P):continue
        for rail in 'DU':
            e=np.array(env[rail,'retired'])
            if (P.min(axis=0)>=e[:3]-.001).all() and (P.max(axis=0)<=e[3:]+.001).all():break
        else:
            points.extend(P)
            continue
        omitted+=1
    pts=np.array(points)
    print('whole bodies omitted by vertex bounds, retained witnesses',omitted,len(pts))
    for d in itertools.permutations([430,80,230]):
        n=counts(d)
        if min(n)<1:continue
        origin=np.array([-282,-346.7,100])+np.array(d)/2
        reach=np.array(d)/2-5.1
        found=[]
        A=[np.arange(ni)*10+o for ni,o in zip(n,origin)]
        for z in A[2]:
            q=pts[np.abs(pts[:,2]-z)<=reach[2]]
            for y in A[1]:
                x=np.sort(q[np.abs(q[:,1]-y)<=reach[1],0])
                lo=np.searchsorted(x,A[0]-reach[0],side='left')
                hi=np.searchsorted(x,A[0]+reach[0],side='right')
                found.extend((hi-lo).tolist())
        assert len(found)==math.prod(n) and min(found)>0
        print(d,'cells, minimum witnesses',len(found),min(found))
    def volume(q,s):
        h=q.intersect(s)
        return h.Volume() if h.Solids() else 0.
    def clashes(q,skip=()):
        b=q.BoundingBox()
        lo,hi=(b.xmin,b.ymin,b.zmin),(b.xmax,b.ymax,b.zmax)
        return sorted(k for k,v in bounds.items() if k not in skip and
                      all(v[j]<hi[j]+.001 and v[j+3]>lo[j]-.001 for j in range(3))
                      and volume(q,host[k])>1e-4)
    for x,w in [(-282,330),(-532,330),(-282,430)]:
        q=cq.Solid.makeBox(-202-x,w,230,(x,-w/2,200))
        h=clashes(q)
        names0=sorted(k for k in kit if k not in ('WPP','sink_rear_budget') and volume(q,kit[k])>1e-4)
        print('rear witness Xmin and width',x,w,'S55',h,'mobile kit',names0)
        assert len(h)==(4 if w==430 else 0) and len(names0)==5
    for key,q in kit.items():
        if key not in ('WPP','sink_rear_budget'):assert not clashes(q)
    for k,r in docks.items():
        if not k.startswith('column_'):continue
        x,y,z,X,Y,Z=vals(r['shape'])
        q=cq.Solid.makeCylinder((X-x)/2,Z-z,((x+X)/2,(y+Y)/2,z))
        assert set(clashes(q,('L_rail','R_rail')))==names(k)
    print('Seven receiver seats and four pilot witnesses agree')
if args.cad:direct(args.cad)
