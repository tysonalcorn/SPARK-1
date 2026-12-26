from core import *
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
def vv(q):
    g=GProp_GProps()
    BRepGProp.VolumeProperties_s(q.wrapped,g,1.e-8)
    return abs(g.Mass())
with zipfile.ZipFile("integrated.zip")as z:
    D=dict(zip(z.read("order.txt").decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read("assembly.brep"))).Solids(),strict=True))
assert len(D)==1033
key=Path('hardware.txt').read_text().splitlines()
A=cq.Shape.importBrep('hardware.brep').Solids()
B=cq.importers.importStep('hardware.step').val().Solids()
assert len(A)==len(B)==len(key)==49
out=[]
for n,a,b in zip(key,A,B,strict=True):
    out.append(dict(id=n,brep_mm3=round(vv(a),7),step_mm3=round(vv(b),7),maxdiff=round(max(abs(vv(q)-vv(a))for q in [D[n],b]),8),valid=all(q.isValid() for q in [D[n],a,b])))
save('exchange',out)
print('exchange',max(x['maxdiff']for x in out),[x['id']for x in out if not x['valid']])
print('model bounds',*[f(bb(q)[i]for q in D.values()) for i,f in enumerate([min]*3+[max]*3)])
F,G,U,H=[dict(list(D.items())[a:b]) for a,b in [(0,331),(331,395),(395,985),(985,1033)]]
print('guards',len(G),'missing mass',set(G)-set(r['id']for r in csv.DictReader(open('upper-source.csv'))))
access=[]
def check(name,k,q,pool):
    hits=[]
    for j,m in pool.items():
        if overlap(bb(q),bb(m)):
            v=vv(q.intersect(m))
            if v>1.e-5:hits.append((j,v))
    access.append(dict(stage=name,id=k,targets=len(pool),hits=len(hits),other=' '.join(j for j,v in hits),mm3=round(sum(v for j,v in hits),6),release=0))
    if hits:print(name,k,hits[:3])
primary={k:q for k,q in H.items() if k.startswith(('yoke','stay','strap','seat'))}
support={k:q for k,q in H.items() if k.startswith(('AMF','MT_BR','keeper','block','under','shoe','stop'))}
# Separate workbench, then over frame on tower, no upper hardware yet.
for k,q in H.items():
    x,y,z,X,Y,Z=bb(q)
    x,y=(X+x)*.5,(Y+y)*.5
    if k.startswith('stay_M5'):
        check('01 inverted seat driver D7',k,cz(x,y,z-120,z,3.5),primary)
    if k.startswith('stop_M4'):
        check('02 strip on lower plate before bracket D5',k,cz(x,y,Z,Z+100,2.5),{a:g for a,g in H.items()if a.startswith(('keeper','under','stop'))})
    if k.startswith('shoe_M5'):
        check('03 top driver D7 before jack',k,cz(x,y,Z,Z+120,3.5),F|primary|{a:g for a,g in support.items()if not a.startswith('AMF')})
    if k.startswith('yoke_M5'):
        check('04 top driver D7 before crown',k,cz(x,y,Z,Z+125,3.5),F|primary|support)
    if k.startswith('crown_M4'):
        check('05 crown D5 before upper',k,cz(x,y,984.7,1104.7,2.5),H|F|{'crown':U['L_crown_plate']})
        check('06 assembled crown D5',k,cz(x,y,984.7,1104.7,2.5),D)
# Axis aligned conservative material sweeps of incoming components excluding intended common faces.
for n,q in primary.items():
    x,y,z,X,Y,Z=bb(q)
    m=box(x,X,y,Y,z,Z+160)
    if n.startswith(('seat','stay_')):check('07 bare seat with legs vertical descent',n,m,F|support)
    if n.startswith('strap_'):check('08 keeper strap 18mm rise',n,box(x,X,y,Y,z-18,Z),F|support)
for k,q in support.items():
    if k.startswith('AMF'):
        y=51 if k.endswith('_1') else -51
        check('09 axial pilot insertion',k,cz(0,y,918.9,1090,25),F|primary|{n:p for n,p in support.items()if k!=n})
        check('10 radial hand gauge D75',k,cz(0,y,935,970,37.5),F|primary|{n:p for n,p in support.items()if k!=n})
        check('11 final collar adjustment D75',k,cz(0,y,935,970,37.5),G)
        # 0.25 gap. Contact test with assembled crown, then obvious overdrive case.
        for gap in [.25,0,-.10]:
            check('12 gap '+str(gap),k,cz(0,y,918.9,980.7-gap,25),U|G)
for k,q in G.items():
    if k.startswith('G2_M3'):
        x,y,z,X,Y,Z=bb(q)
        a=1 if x>0 else -1
        check('13 collar D3.2 driver',k,cx(*sym(a,max(abs(x),abs(X)),max(abs(x),abs(X))+100),(y+Y)/2,(z+Z)/2,1.6),D)
# Exact volume witness for clearances between keeper and frame.
for k,q in support.items():
    if k.startswith(('under_','MT_BR','keeper_')):
        candidates=[(q.distance(v),j)for j,v in F.items() if all(min(bb(q)[d+3],bb(v)[d+3])+20>max(bb(q)[d],bb(v)[d]) for d in range(3))]
        if candidates:print(k,min(candidates))
save('access',access)
print('access',len(access),sum(bool(r['hits'])for r in access))
if len(sys.argv)>1:
    peers=[]
    for stem,h1,h2 in zip(sys.argv[1:],['fb551b281f560124e77376ff85abbc3edd4a2a54cc51b368f00352b073709430','9a65e212fd09bdefeb3967a533113ec61de9e4452c7c60a22633ad35911aa1cd'],['defd52fad5092654bc9c91c4a37a15aab9c7bd2fa6d0b99453cedb453d30f329','4002ec7b09bd00bfc012a7f04bbad13ea0e1030a37e2f8fd4da5076ade97e687'],strict=True):
        access=[]
        f=Path(stem+'.csv');w=Path(stem+'.zip')
        assert (sha(f.read_bytes()),sha(w.read_bytes()))==(h1,h2)
        rows=list(csv.DictReader(f.open()))
        with zipfile.ZipFile(w)as z:
            QQ=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
        T={r['id']:q for r,q in zip(rows,QQ,strict=True)}
        assert len(T)==len(QQ)and max(abs(x-y)for r,q in zip(rows,QQ)for x,y in zip(bb(q),map(float,r['bounds'].split())))<.01
        for k,q in (H|G|U).items():check(f.stem,k,q,T)
        print('peer',f.stem,len(T),len(access),sum(a['hits']for a in access))
        peers+=access
    save('peer',peers)
