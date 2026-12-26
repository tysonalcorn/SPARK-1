"""One-part alternative to the keyed case. Isolate the lower tapped lands from the lateral brake windows."""
from anchor import *
from cadquery import importers
V=unpack('raised-clearance')
p=V['case']
old=p
for a in [90,270]:
 p=p.fuse(ring(55.6,71,878.8,886).intersect(rz(box(52,74,-9.1,9.1,878,887),a))).clean()
p=drill(p,59,872,884.5,2,6,30).clean()
assert p.isValid() and len(p.Solids())==1
p.exportStep('case-lift.step')
q=importers.importStep('case-lift.step').val()
assert len(q.Solids())==1 and q.isValid()
A=[];B=[]
for k,t in [('old',old),('lift',q)]:
 V['case']=t
 audit(A,k,'case',t,V,('case',))
 for a in (90,270):
    for d in (6,8,10):
        for z in [883.5,890.5]:
            probe=cq.Solid.makeCylinder(d/2,24.9,(54.1,0,z),(1,0,0))
            audit(A,k,'out_%d_d%d_z%.1f'%(a,d,z),rz(probe,a),V)
 for j,(x,y) in enumerate(station(59,6,30)):
    r=ring(2.06,2.17,873,883.5).translate((x,y,0))
    B.append(dict(version=k,index=j,surround_mm=round(vol(r.intersect(t))/vol(r)*10.5,5),g=vol(t)*.0027,delta_g=vol(t)*.0027-vol(old)*.0027,Z=t.Center().z,release=0))
save('case-ports',A);save('case-metal',B)
print(B[-1])
