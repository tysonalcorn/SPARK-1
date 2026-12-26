"""Cross-study only. Tapped cylinders at nominal major diameter."""
from core import *
S=unpack('S43')
roles={r['id']:r['role'] for r in csv.DictReader(open('L20.csv'))}
w={r['id']:float(r['g']) for r in csv.DictReader(open('L20.csv'))}
D={k[4:]:q for k,q in S.items()if k.startswith('L20-')}
F={k:q for k,q in S.items()if not k.startswith(('L20-','S43-spine'))}
assert len(D)==716 and len(F)==1247
A={k:q for k,q in D.items()if roles[k]in ('upper','guard','spinning crown')or k.startswith('stay_')}
assert len(A)==668
N={};m=[];hits=[];test=[]
def add(k,q,role,material='Al',g=None):
    q=q.clean()
    assert len(q.Solids())==1 and q.isValid()and k not in N,k
    N[k]=q
    m.append(dict(id=k,group=role,material=material,g=round(g or vol(q)*(.0027 if material=='Al'else .00785),5),bounds=brief(q),release=0))
def m5(k,x,y,z,L,role):add(k,cap(x,y,z,2.5,5,L,4,4.38),role,'steel')
# A 30 mm opening replaces the 26 mm feed in the crown. External edge and bearing pattern unchanged.
old=A['crown']
A['crown']=bore(old,0,0,980,985,15).clean()
assert A['crown'].isValid() and len(A['crown'].Solids())==1
# Conservative mass. Keep the original allocation for the modified plate.
for k,q in A.items():
    m.append(dict(id=k,group=roles[k],material='carry',g=w[k],bounds=brief(q),release=0))
# Four stay heads enter from underside, before placing either rail.
base=ring(24,86,877.7,890.4).fuse(ring(47,61,890.4,891.4))
for sign in (-1,1):
    q=S['S43-spine'+str(sign)]
    assert abs(vol(q)-154866.875493)<.001
    for j in (-1,0,1):
        x,y=sign*66,46*j
        base=bore(base,x,y,876,892,2.95);base=bore(base,x,y,885,892,5.2)
        q=bore(q,x,y,864,879,2.5)
        m5('tie_M5_'+str((x,y)),x,y,885,18,'bridge')
    add('spine'+str(sign),q,'support')
bear=drill(drill(drill(ring(27.5,60,891.4,906.4),32.5,891,907,2.5),52.5,891,907,2.75),52.5,901,907,4.75)
add('CRBF5515ATUU',bear,'race','envelope',960)
for i,(x,y) in enumerate(station(52.5)):
    base=bore(base,x,y,876,892,2.5)
    m5('outer_M5_'+str(i),x,y,901,20,'race')
shell=ring(66.5,69.5,890.4,936.5).fuse(ring(69.5,83,890.4,900.4)).fuse(ring(63.5,66.5,907,911))
for i,(x,y)in enumerate(station(76,n=8,phase=16)):
    base=bore(base,x,y,876,892,2.5)
    shell=bore(shell,x,y,889,912,2.85)
    m5('case_M5_'+str(i),x,y,900.4,20,'case')
add('stator_seat',shell,'case')
add('base',base,'bridge')
add('QTR_A_133_25N',ring(42,66.5,911,936.5),'motor','envelope',925)
hub=ring(22.5,38,906.4,909.4).fuse(ring(22.5,42,909.4,916.4)).fuse(ring(37.4,42,916.4,970)).fuse(ring(42,46,954,970))
hub=drill(hub,32.5,906,918,2.8)
# Stub for the rotary joint passes through the central spindle. Inclined web straddles axial leads.
bar=box(-38,38,-5.3,5.3,916.4,921.4).intersect(cz(0,0,915,922,37.2))
bar=bar.fuse(cz(0,0,788,921.4,6.3))
for sign in [-1,1]:bar=bore(bar,sign*32.5,0,915,922,2.8)
add('rotary_driver',bar.rotate((0,0,0),(0,0,1),45),'spinning hub')
for i,(x,y)in enumerate(station(32.5)):
    h=5 if i in [1,5] else 0
    m5('inner_M5_'+str(i),x,y,916.4+h,20+h,'spinning hub')
lid=ring(21,46,970,980.7)
for i,(x,y)in enumerate(station(41.7,phase=22.5)):
    hub=bore(hub,x,y,957,971,1.5)
    lid=bore(lid,x,y,969,982,1.75)
    lid=bore(lid,x,y,977,982,3.1)
    add('lid_M3_'+str(i),cap(x,y,977,1.5,3,16,2.5,2.75),'spinning lid','steel')
for x,y in station(30,6,30):lid=bore(lid,x,y,969,982,2)
add('rotor_hub',hub,'spinning hub')
add('output_cap',lid,'spinning lid')
H=N|A
for k,q in H.items():
    for j,v in (F|H).items():
        if k==j or (j in H and j<k) or (k in A and j in A) or not overlap(bb(q),bb(v)):continue
        h=vol(q.intersect(v))
        if h>1.e-5:
            print('hit',k,j,h,flush=True)
            hits.append((k,j,h))
        else:h=0
        test.append(dict(id=k,other=j,mm3=h,release=0))
save('mass',m)
save('fit',test)
print('CAD',len(H),len(N),len(F),len(test),len(hits),sum(r['g']for r in m),flush=True)
export('head',H)
save_cad('parts',{k:q for k,q in N.items()if k not in ('QTR_A_133_25N','CRBF5515ATUU')}|{'crown':A['crown']})
