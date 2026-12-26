"""Local comparison only. Replace the retired S43 parts with S44 original solid records and R47 decorated cover halves."""
from core import *
import pickle
D=unpack('vehicle')
retired=set(r['id']for r in csv.DictReader(open('s44-retire.csv')))
assert len(retired)==52 and retired.issubset(D)
pool={k:q for k,q in D.items()if k not in retired}
wires=dict(zip(Path('rotary.txt').read_text().splitlines(),cq.Shape.importBrep('rotary.brep').Solids(),strict=True))
N=unpack('s44-preview')
rel=cq.importers.importStep('r47-cowl-study.step').val().Solids()
R={};added=0
for q in rel:
    s=1 if q.Center().y>0 else -1
    k='cowl_'+str(s)
    original=N[k]
    assert abs(vol(original)-147946.3378)<.02 and q.isValid()
    assert vol(original.cut(q))<.001
    added+=(vol(q)-vol(original))*.00127
    # Partition the relief skin by its actual geometry, assigned in-mass finish only.
    for t,v in enumerate(q.cut(original).Solids()):
        shade='F36A17'if 250<v.Center().z<285 else '243659'
        R[k+'__'+str(t)+'__'+shade]=v
    R[k+'__base__F1E5D1']=original
    N[k]=q
print(len(N),len(R),'relief grams',added)
assert all(q.isValid() for q in N.values())
ok=pool|wires;rows=[];counts=[]
def test(c,k,q,obs):
    num=0;hits=0
    for j,v in obs.items():
        if k==j or not overlap(bb(q),bb(v)):continue
        num+=1;h=vol(q.intersect(v))
        if h>1e-4:
            hits+=1
            if c=='fit':print('hit',k,j,round(h,4))
            rows.append(dict(case=c,id=k,other=j,volume_mm3=round(h,6),release=0))
    counts.append(dict(case=c,id=k,narrow=num,hits=hits,release=0))
for k,v in N.items():
    test('fit',k,v,ok)
    ok[k]=v
save('joint-fit',counts)
save('joint-hits',rows) if rows else None
print('seat',sum(r['hits']for r in counts),sum(r['narrow']for r in counts))
export('joint',pool|N)
export('reliefs',R)
idx=[]
with open('joint.dat','wb')as f:
    for k,q in ({j:s for j,s in N.items()if j not in ['cowl_-1','cowl_1']}|R).items():
        shade=k.split('__')[-1]if '__' in k else ('F67219'if k=='trim_tray' else 'F0E3CE'if k=='trim_forearm'else '303D4D'if 'M' in k else '80949E')
        cover=k.startswith(('cowl','tube_','trim_','bezel_'))
        idx.append(dict(feature=k,root=k.split('__')[0],finish=shade,cover=int(cover),release=0))
        pts,fs=q.tessellate(.03,.15)
        pickle.dump((k,'vehicle',cover,shade,np.array([v.toTuple()for v in pts],dtype='f'),np.array(fs,dtype='i')),f,protocol=5)
save('joint-index',idx)
print('mesh',len(idx))
for k,q in list(N.items()):
    if k.startswith('cowl_M4'):
        _,y,z,_,Y,Z=bb(q)
        test('tool',k,cx(273,423,(y+Y)/2,(z+Z)/2,8),ok)
for k in ['cowl_-1','cowl_1']:
    q=N[k]
    fixed={j:v for j,v in ok.items() if not j.startswith('cowl_M4') and j!=k}
    for n in [0,2,5,10,15,20,30,45,65,90,125,150,180,220]:
        test('withdrawal '+str(n),k,q.translate((n,0,0)),fixed)
save('joint-fit',counts)
if rows:save('joint-hits',rows)
print('challenges',sum(r['hits']for r in counts),sum(r['narrow']for r in counts))
