"""Separate bearing and direct-drive space study. Rings are machining reserves only."""
from core import *
def ring(ri,ro,z,Z):
    return cz(0,0,z,Z,ro).cut(cz(0,0,z-1,Z+1,ri))
def holes(q,r,z,Z,R):
    for i in range(8):
        t=math.radians(45*i)
        q=q.cut(cz(r*math.cos(t),r*math.sin(t),z,Z,R))
    return q
# Fit controls use zero contact faces only for the named pilot surfaces.
# No guessed electromagnetic airgap or split between moving and stationary motor material.
bear=holes(holes(holes(ring(17.5,47.5,885,900),41.5,884,901,2.25),41.5,895.6,901,4),22.5,884,901,2)
base=holes(ring(37,49.5,871,885),41.5,870,886,2)
rotor=holes(ring(17.5,55.5,907,913).fuse(ring(17.5,28,900,907)).fuse(ring(49.5,55.5,875,907)),22.5,899,914,2.25).clean()
shell=ring(80,88,871,907)
C={'IKO_reserve':bear,'stationary_pedestal':base,'rotating_bridge':rotor,'QTR25_undivided_reserve':ring(55.5,80,877,902.5),'housing_band':shell,'reserved_feed':cz(0,0,865,926,16)}
R=[]
def hit(k,s,q,pool):
    h=[n for n,u in pool.items()if overlap(bb(q),bb(u)) and vol(q.intersect(u))>1.e-5]
    R.append(dict(control=k,angle=s,hits=len(h),other=' '.join(h),release=0))
for (k,q),(j,r) in combinations(C.items(),2):hit('assembly '+k,0,q,{j:r})
for i in range(8):
    th=math.radians(45*i)
    for r,Z,name,rr in [(41.5,895.6,'outer',3.6),(22.5,913,'inner',4.0)]:
        q=cz(r*math.cos(th),r*math.sin(th),Z,1030,rr)
        hit(name+' tool in sequence',45*i,q,{j:s for j,s in C.items()if j!='rotating_bridge' or r<30})
        if r>30:hit('outer tool late',45*i,q,{'rotating_bridge':rotor})
for angle in range(0,360,5):
    hit('bridge rotation against fixed bands',angle,rotor.rotate((0,0,0),(0,0,1),angle),{j:s for j,s in C.items()if j!='rotating_bridge' and j!='QTR25_undivided_reserve'})
save('yaw-fit',R)
save_cad('yaw-reserves',C)
print(len(R),sum(r['hits']for r in R),[r for r in R if r['hits']and r['control']!='outer tool late'][:3])
print('proxy grams',[(k,round(vol(C[k])*.0027,1))for k in ('housing_band','rotating_bridge','stationary_pedestal')])
