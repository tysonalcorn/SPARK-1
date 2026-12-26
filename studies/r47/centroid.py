"""Centroid provenance. Run from R47 root with CadQuery 2.7."""
import csv,io,hashlib,zipfile,cadquery as cq
from pathlib import Path
def raw(name,digest):
    b=(Path('inputs')/name).read_bytes()
    assert hashlib.sha256(b).hexdigest()==digest
    return b
def zbuf(b):return zipfile.ZipFile(io.BytesIO(b))
def table(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def shapes(z,names=None):
    if names is None:names=z.read('order.txt').decode().splitlines()
    s=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    assert len(s)==len(names)
    return s
L=zbuf(raw('SPARK-1-L21-review.zip','de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86'))
G=zbuf(raw('SPARK-1-G42-frozen.zip','1e492d9f4a2bb7ecded0f22fd6a6378bd213953f1cfb4bf8844682251a66c789'))
T=zbuf(raw('SPARK-1-R46-trade.zip','86865a1c56de8f96034d85bc94e3365fac0d0888d62898b3a07dd224ae390d05'))
p=table(raw('parts.csv','a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50'))
arm=shapes(zbuf(raw('assembly.zip','ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc')),p)
A={r['id']:s for r,s in zip(p,arm) if r['module']=='06-arm'}
R=table(G.read('studies/g42/results/adapter.csv'))
B={r['id']:s for r,s in zip(R,shapes(zbuf(G.read('studies/g42/results/Envelope.zip')),R))}
Q=zbuf(L.read('head.zip'));H=dict(zip(Q.read('order.txt').decode().splitlines(),shapes(Q)))
data=[]
def add(group,n,m,lo,hi,obj=None,rho=0):
    if obj is not None:
        z=obj.Center().z
        assert lo-.011<=z<=hi+.011
        if rho:assert abs(obj.Volume()*rho/1e6-m)<1e-5,(n,obj.Volume(),m,rho)
        z1=z2=z
    else:z1,z2=lo,hi
    data.append([group,n,m,lo,hi,z1,z2,int(obj is not None),0])
for t in table(T.read('moments.csv')):
    g=t['group'];n=t['id'];r=t['basis']
    if g=='head':continue
    density=float(r.split()[-1]) if r.startswith('S30 proxy') else 0
    obj=A[n] if density else B[n] if g=='adapter' else None
    if g=='adapter':density=7.85 if n.endswith('_end')else 2.70
    add(g,n,float(t['mass_kg']),float(t['low_z_mm']),float(t['high_z_mm']),obj,density)
for t in table(L.read('mass.csv')):
    n=t['id'];b=list(map(float,t['bounds'].split()))
    rho={'Al':2.7,'steel':7.85}.get(t['material'],0)
    add('L21',n,float(t['g'])/1000,b[2],b[5],H[n] if rho else None,rho)
for t in table(L.read('upper.csv')):
    if t['category']=='post fasteners':
        add('screws',t['id'],float(t['grams'])/1000,874.25,874.25)
add('lead','leads',.063,950,950)
with open('zledger.csv','w',newline='')as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('group id mass_kg old_min old_max new_min new_max uniform_centroid release'.split())
    w.writerows(data)
print('Terms, re-centered elements',len(data),sum(t[7]for t in data))
for k in ('arm','adapter','L21','total'):
    sub=[r for r in data if k=='total' or r[0]==k]
    print(k,sum(r[2]for r in sub),[sum(r[2]*(r[i]-300)/1000 for r in sub) for i in range(3,7)])
