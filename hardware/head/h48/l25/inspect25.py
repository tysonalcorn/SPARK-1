from panels import *
P=unpack('panels');H=unpack('pickup')
def amend(T):return {k:q for k,q in T.items()if not (k.startswith('J24_M4_') and k[-1] in '23')}
V=unpack('S46');B=unpack('L24-bench')
A={k:v for k,v in V.items()if k[:3] not in [f'Q{i}_'for i in range(4)]}
T={k:v for k,v in B.items() if not k.startswith('J24_door')}
assert len(A)==2007 and len(T)==658
A=amend(A);T=amend(T)
export('table',T|P);export('reference',A|P)
print('counts',len(T|P),len(A|P))

from functools import lru_cache
@lru_cache(None)
def cached(q):return bb(q)
rows=[]
def sweep(i,subject,q,B,d=0):
 H=[];n=c=0
 for k,v in B.items():
    n+=1
    if not overlap(cached(q),cached(v)):continue
    c+=1;V=vol(v.intersect(q))
    if V>1e-5:H.append((k,round(V,4)))
 if H:print(i,subject,d,H[:3])
 rows.append(dict(quadrant=i,feature=subject,delta=d,considered=n,close=c,clashes=len(H),hits=str(H),release=0))

for tag,Q in [('table',T),('host',A)]:
 pool=dict(Q)
 for k,q in (P|H).items():
    sweep(int(k[1]),tag+k,q,pool)
    pool[k]=q
save('static',rows);rows=[]
def driver(x,y,z,r,L=120):return cx(x,x+33,y,z,r).fuse(cx(x+33,x+L,y,z,3.1),cx(x+L,x+L+72,y,z,12))
A|=P
for i in range(4):
 O=A|{k:q for k,q in H.items()if k.startswith('L%d_'%i)}
 for j in (0,1):
    a=angle(i,j);tag='L%d_%d_'%(i,j)
    Q=H[tag+'shoe']
    pool={k:v for k,v in O.items()if not k.startswith((tag+'shoe',tag+'service'))}
    for d in [0,.1,.5,1,2,4,8,12,18,24,36,48]:
        sweep(i,tag+'shoe',Q.translate((d*math.cos(math.radians(a)),d*math.sin(math.radians(a)),0)),pool,d)
    for k in (-1,1):
        key=tag+'service'+str(k)
        sweep(i,key,rz(driver(158,k*4.85,z,3.85),a),{n:v for n,v in O.items()if n!=key})
        if j==0:
            key='L%d_M4x16_%d'%(i,(0 if k<0 else 1))
            sweep(i,key,rz(driver(146.1,k*6,923.8,3.8,169),at(i)),{n:v for n,v in O.items()if n!=key})
 save('drivers',rows)

def hits(obs,q):
 o=[]
 for k,v in obs.items():
    if not overlap(cached(q),cached(v)):continue
    a=vol(q.intersect(v))
    if a>1e-4:o.append((k,round(a,5)))
 return o
def run(i):
 global rows
 rows=[];ad=[]
 u,v=[(1,1),(-1,1),(-1,-1),(1,-1)][i]
 door=cq.Compound.makeCompound([q for k,q in (P|H).items()if k.startswith('L%d_'%i)and not any(t in k for t in ['pad','bushing','M4x'])])
 pool={k:q for k,q in A.items()if bb(q)[2]<978 and bb(q)[5]>916 and not k.startswith('L%d_'%i)and not k in ('J24_M4_%d_2'%i,'J24_M4_%d_3'%i)}
 pool={k:q for k,q in pool.items() if math.hypot(max(abs(bb(q)[0]),abs(bb(q)[3])),max(abs(bb(q)[1]),abs(bb(q)[4])))>118}
 for d in [0,.05,.15,.35,.5,1,1.5,2,3,4,5,6,8,10,14,18,22,26,32,40,48,60,72,86,100,125,155,180,210,250,300,355,390]:
    sweep(i,'translation',door.translate((u*d,0,0)),pool,u*d)
 for dx,dy,dz,tilt in [(e,.45,.45,.12) for e in [0,.25,.5,1,1.5]]+[(2,.45,.45,.12),(4,.45,.45,.12),(12,.45,.45,.12),(40,.45,.45,.12),(80,.45,.45,.12),(140,.45,.45,.12),(210,.45,.45,.12),(320,.45,.45,.12),(2,1.25,1.5,.2),(40,1.25,1.5,.2)]:
    for wy,wz in product([1,-1],repeat=2):
        p=(u*76,v*111,923.8)
        q=door.rotate(p,(p[0]+1,p[1],p[2]),wz*tilt).rotate(p,(p[0],p[1],p[2]+1),wy*tilt)
        h=hits(pool,q.translate((u*dx,dy*wy,dz*wz)))
        ad.append(dict(i=i,x=u*dx,y=dy*wy,z=dz*wz,tilt=tilt,n=len(h),who=str(h),release=0))
 save('drift'+str(i),ad)
 print('drift',i,sum(r['n']>0 and r['tilt']==.12 for r in ad),sum(r['n']>0 for r in ad))

 return rows,ad
from multiprocessing import get_context
with get_context('fork').Pool(4) as pool:result=pool.map(run,range(4))
save('access2',rows+sum((t for t,d in result),[]))
save('drift2',sum((d for t,d in result),[]))
