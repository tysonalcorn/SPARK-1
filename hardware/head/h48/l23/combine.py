"""Reconcile the actual S45 retrieval cover with the S44/L23 envelope independently."""
from neck import *
import pickle
Q=unpack('joint')
del Q['1711-S25_perch']
P=Path('interface45')
A=dict(zip((P/'order.txt').read_text().splitlines(),cq.Shape.importBrep(str(P/'assembly.brep')).Solids(),strict=True))
for k,q in A.items():assert q.isValid()and len(q.Solids())==1
c=Q['1705-S25_line']
v=A['S45_keel']
print('distance',v.distance(c),'nominal wire',vol(c)/(math.pi*2.4**2))
rows=[]
def check(k,q,obs,d):
    hits=[];n=0
    for j,b in obs.items():
        if k==j or not overlap(bb(q),bb(b)):continue
        n+=1
        V=vol(q.intersect(b))
        if V>1e-4:hits.append((j,round(V,5)))
    rows.append(dict(item=k,shift=d,broad=n,hits=len(hits),objects=str(hits),release=0))
    if hits:print(k,d,hits[:3])
for k,q in A.items():check(k,q,Q|A,0)
D={k:q for k,q in (Q|A).items()if not k.startswith('S45_M4x30')}
for d in [.2,.5,1,1.5,2.5,3,4,5,6,8,10,12,15,18,21,24,27,30,40,50,60,70,95,120,160,210]:
    check('S45_keel',v.translate((0,-d,0)),D,d)
for t in [-.5,.5]:
    for u,w in product([-1,1],repeat=2):
        check('S45_keel',v.translate((u*t,0,w*t)),{k:q for k,q in (Q|A).items()if k!='S45_keel'},'shift X,Z '+str(u*t)+' '+str(w*t))
save('S45-extraction',rows)
export('combination',Q|A)
def wedge(x,w):
 return cq.Workplane('XZ',origin=(x,-209.9,436)).polyline([(0,-8),(w,-8),(w+6,8),(6,8)]).close().extrude(1).val()
pieces={};q=v
for i,(x,w)in enumerate([(-184,54),(-122,7),(-108,7)]):
    t=wedge(x,w);piece=q.intersect(t);q=q.cut(t);pieces['land'+str(i)]=piece
    assert piece.isValid()and len(piece.Solids())==1
pieces['keel']=q
assert abs(vol(v)-sum(vol(q)for q in pieces.values()))<.1
with open('S45.dat','wb')as f:
    for k,q in ({j:p for j,p in A.items()if j!='S45_keel'}|pieces).items():
        h=k.startswith(('land','keel','S45_M4'))
        s='F77318' if k in ['land1','land2']else 'F0E3CE' if k=='keel'else '96A6B0' if 'insert' in k else '20355A'
        v,t=q.tessellate(.02,.12)
        pickle.dump((k,'vehicle',h,s,np.array([w.toTuple()for w in v],dtype='f'),np.array(t,dtype='i')),f,protocol=5)
print(len(Q|A),len(rows))
