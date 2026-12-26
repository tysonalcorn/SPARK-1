"""Mutually exclusive G41 adapter. No changes to incoming peers. Paths to tower and Cradle stems."""
from core import *
def readpeer(name,c,h):
    assert sha(Path(name+'.csv').read_bytes())==c and sha(Path(name+'.zip').read_bytes())==h
    with zipfile.ZipFile(name+'.zip')as z:
        bodies=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    rows=list(csv.DictReader(open(name+'.csv')))
    assert max(abs(a-b)for q,r in zip(bodies,rows,strict=True)for a,b in zip(map(float,r['bounds'].split()),bb(q)))<.01
    return {r['id']:q for q,r in zip(bodies,rows)}
T=readpeer(sys.argv[1],'fb551b281f560124e77376ff85abbc3edd4a2a54cc51b368f00352b073709430','defd52fad5092654bc9c91c4a37a15aab9c7bd2fa6d0b99453cedb453d30f329')
C=readpeer(sys.argv[2],'9a65e212fd09bdefeb3967a533113ec61de9e4452c7c60a22633ad35911aa1cd','4002ec7b09bd00bfc012a7f04bbad13ea0e1030a37e2f8fd4da5076ade97e687')
assert T.keys()&C.keys()=={'T_interface'}
F=T|C
assert len(F)==443
with zipfile.ZipFile("integrated.zip")as z:
    D=dict(zip(z.read("order.txt").decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read("assembly.brep"))).Solids(),strict=True))
G,U,H=[dict(list(D.items())[a:b]) for a,b in [(331,395),(395,985),(985,1033)]]
L={};changes={};m=[];out=[]
def add(k,q):
    q=q.clean()
    assert q.isValid() and len(q.Solids())==1
    L[k]=q
    if k not in H or q!=H[k]:changes[k]=q
    steel='M4' in k or 'M5' in k
    mass=630 if k.startswith('AMF')else vol(q)*(.00785 if steel else .0027)
    m.append(dict(id=k,role='saddle' if k.startswith(('block','under','shoe','AMF'))else 'primary',grams=round(mass,6),bounds=' '.join('%.6f'%v for v in bb(q)),release=0))
def check(stage,k,q,pool):
    hits=[]
    for j,r in pool.items():
        if overlap(bb(q),bb(r)):
            v=vol(q.intersect(r))
            if v>1.e-5:hits.append((j,v))
    out.append(dict(stage=stage,id=k,targets=len(pool),hits=len(hits),other=' '.join(j for j,v in hits),mm3=round(sum(v for j,v in hits),6),release=0))
    if hits:print(stage,k,hits[:3])
for k,q in H.items():
    if k.startswith(('AMF','yoke','strap','seat','shoe','under','block','MT_BR','stop','keeper')):continue
    L[k]=q
    add(k,q)
for b in [-1,1]:
    y=b*51
    seat=box(-88,88,*sym(b,99.6,150.4),865,877.7).cut(box(-16,16,*sym(b,135,153),864,879))
    low=box(-47.625,47.625,y-38.1,y+38.1,854.3,867)
    for a in [-1,1]:
        key=str(a)+'_'+str(b)
        x=a*26
        strap=box(x-8,x+8,*sym(b,99.6,150.4),832.3,845)
        for t in [-1,1]:
            j=b*(125+15*t)
            seat=seat.cut(cz(x,j,864,879,2.85));strap=strap.cut(cz(x,j,831,846,2.5))
            add('yoke_M5_'+key+str(t),cap(x,j,877.7,2.5,5,45,4,4.36))
            low=low.cut(cz(27*a,y+28*t,853,869,2.5))
            add('shoe_M5_'+str((a,t,b)).replace(', ','_'),cap(27*a,y+28*t,917.8,2.5,5,60,4,4.36))
        add('strap_'+key,strap)
        seat=seat.cut(cz(76*a,111*b,864,879,2.85)).cut(cz(76*a,111*b,864,870.5,4.9))
    add('seat_'+str(b),seat)
    add('under_'+str(b),low)
    add('block_'+str(b),H['block_'+str(b)].translate((0,0,-1.1)))
    jack=cz(0,y,917.8,980.45,25).fuse(cz(0,y,908.8,917.8,5.95)).fuse(cz(0,y,895.8,908.8,5))
    add('AMF_75788_'+str(b),jack)
for k,q in G.items():
    if k.startswith('N9_fixed'):
        y=51*int(k.split('_')[-1]);G[k]=q.cut(box(-41,41,y-41,y+41,889,926)).clean()
        assert G[k].isValid()and len(G[k].Solids())==1
        changes[k]=G[k]
save('G41-installed',m)
for k,q in L.items():
    check('seated',k,q,F|U|G|{j:r for j,r in L.items()if j!=k})
for k,q in (U|G).items():check('retained',k,q,F)
for k,q in L.items():
    x,y,z,X,Y,Z=bb(q)
    if k.startswith(('seat','stay_')):
        check('seat descent',k,box(x,X,y,Y,z,Z+150),F|{n:r for n,r in L.items()if n.startswith(('block','AMF','shoe','under'))})
    if k.startswith('strap'):
        check('strap rise',k,box(x,X,y,Y,z-18,Z),F)
    if k.startswith(('yoke_M5','shoe_M5','crown_M4')):
        check('before shell tool',k,cz((x+X)/2,(y+Y)/2,max(Z,984.7)if k.startswith('crown')else Z,Z+120,2.5 if k.startswith('crown')else 3.5),F|L|{'crown':U['L_crown_plate']})
    if k.startswith('under_'):
        # Must be installed on the loose upper bridge. Check lowering together to final seat.
        check('lower plate preattached descent',k,box(x,X,y,Y,z,Z+120),{n:r for n,r in F.items()if not n.startswith('upper')})
    if k.startswith('AMF'):
        check('top entry',k,cz(0,(y+Y)/2,917.8,1100,25),F|{n:r for n,r in L.items()if n!=k})
for k,q in F.items():
    if k.startswith(('top-','top1','cap-','cap1')):
        x,y,z,X,Y,Z=bb(q)
        check('G41 top tool',k,cz((x+X)/2,(y+Y)/2,Z,Z+98,4.5),L)
save('G41-fit',out)
print('changes',len(changes),'trial',len(L),'rows',len(out),'clashes',sum(r['hits']for r in out))
assert not F.keys()&(L|U|G).keys()
save_cad('G41-delta',{k:r for k,r in changes.items()if not k.startswith('AMF')})
export('G41-trial',F|G|U|L)
