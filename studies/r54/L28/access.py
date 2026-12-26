"""Seat fit, body in/out and hardware service actions. Order matters."""
from options import *
V=unpack('raised-clearance');D=unpack('carrier');D=pick(D,variants(D),'park')
V.update(D)
F={r['id']:int(r['stage'])for r in rows('carrier-mass')}
def driver(q,k):
 x,y,z,X,Y,Z=bb(q);a=(x+X)/2;b=(y+Y)/2
 if k.startswith(('disk_','tiefoot_','br_','foot_')):
    shank=cz(a,b,z-106,z,3.2 if k.startswith('disk')else 3.85)
    grip=cz(a,b,z-200,z-106,12)
 else:
    shank=cz(a,b,Z,Z+106,3.85 if k.startswith(('U24','outer','inner'))else 3.1)
    grip=cz(a,b,Z+106,Z+200,12)
 return shank.fuse(grip)
# Rings and retaining cylinders are blocked by their own hardware in the late state. No pitch-motion assumption.
B=[]
for k,q in D.items():
 if k.startswith(('br_M','tiefoot','disk_M','foot_M','shelf_M','inner_M','outer_M','hub_M','top_M','lipfix','topflat')):
    t=driver(q,k)
    pool={i:j for i,j in D.items()if F[i]<=F[k] and i!=k}
    audit(B,'early',k,t,pool)
    # exclusion for own fastener only, before external tool sweeps through the body
    audit(B,'late',k,t,V,(k,))
save('drivers',B)
P={k:q for k,q in V.items() if k.startswith('U24_neck')}
assert len(P)==6
H={k:q for k,q in V.items()if k not in D and not k.startswith('J24_')and bb(q)[2]<875}
Q=[]
for k,q in P.items():
 for name,pool in [('bare',H|{i:v for i,v in D.items()if F[i]<=12}),('complete',V)]:
    audit(Q,name,k,driver(q,k),pool,(k,))
save('deck',Q)
# Full unidirectional insertions as conservative volumes of revolution. Reverse paths are identical after stripping later items.
A=[]
def test(part,q,stage,skip=()):
 pool={k:v for k,v in D.items()if F[k]<stage and k not in skip}
 audit(A,'in_out',part,q,pool)
test('brake before shaft',ring(23.5,54,875,1080),1)
test('case',ring(55.6,71,873,1080),2)
test('motor reference',ring(37,57.52,899.4,1080),3)
# flange gas clearance and upper shaft diameter change in the press-in direction
test('field and hub',ring(16,30.65,891.65,1080).fuse(ring(28.76,36.98,906.4,1080)),4)
test('bearing shelf',ring(45,71,934.7,1080),6)
test('bearing',ring(27.5,60,945,1080),7)
test('rotating cap',ring(16,37.5,960,1080).fuse(ring(37.5,53,961,1080)),8)
test('upper',ring(17.8,53,969.4,1080),9)
test('capture ring',ring(81,98.5,960.3,1080),10)
for i in range(4):
 a=posts[i]
 # Project the full moving key into the open clearance sector
 q=rz(box(92.5,114,-10,10,967.5,1080),a)
 if i in [0,3]:q=q.fuse(rz(box(95.6,100,-4,4,960.7,968),a))
 test('lip'+str(i),q,11)
test('crown',cz(0,0,980.7,1180,151),13)
save('in-out',A)
# radial clearances and total travel of the separate emergency interface
C=[]
for x in [0,.2,.5,.54,.55,.56,.75,.84,.85,.86]:
 for k,s in [('CRBF5515ATUU',cz(x,0,945,960,26.95)),('mayr_body',cz(x,0,891.65,897.4,30.65))]:
    audit(C,'offset',k+'_'+str(x),s,{k:D[k]})
save('alignment',C)
# Recheck raised-clearance model with paired park keys. Earlier assembly covariance is preserved.
R=[]
for k in ('ledge','lip_0','lip_3'):
 audit(R,'static',k,D[k],V,(k,))
save('paired',R)
