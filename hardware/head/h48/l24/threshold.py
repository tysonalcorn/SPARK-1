from neck import *
N=unpack('core24')
B=N['outer_clamp'];I=N['inner_clamp'];C=N['crown']
# Whole annulus checks including voids, at nominal global coordinates
rows=[]
for label,a,b,z,Z,q in [('track',43,48.1,980.7,984.7,C),('fence',43.6,47.6,976,979.7,B),('upper_stop',39.4,44.3,976,978.7,B),('lower_stop',39.4,44.3,972.9,974.8,I)]:
 h=ring(a,b,z,Z)
 rows.append(dict(label=label,ID=a*2,OD=b*2,z=z,Z=Z,missing_mm3=vol(h.cut(q)),release=0))
print(rows);save('track',rows)
R=[]
for dz in [0,.45,.60,.65,.75]:
 c=C.translate((0,0,dz));i=I.translate((0,0,dz))
 for a,z,d,theta in [(a,980.20-dz/2,d,0) for a in [0,90,180] for d in [1.2,1.6,2.0]]:
    # Stop at r37.5 or 43.9 for hook
    r=43.9 if z==974 else 37.5
    w=rz(cx(r,201,0,z+dz,d/2).rotate((r,0,z+dz),(r,1,z+dz),-theta),a)
    hit=vol(i.intersect(w))
    stationary=vol(B.intersect(w))
    roof=0 if stationary>1e-6 else vol(c.intersect(w))
    R.append(dict(dz=dz,diam=d,angle=a,z=z,theta=theta,target=hit,fence=stationary,crown_if_clear=roof,passes_to_target=int(hit>1e-6 and stationary+roof<1e-6),release=0))
 print('at',dz,'D1.6 and above clear to target',sum(x['passes_to_target']for x in R if x['dz']==dz and x['diam']>=1.6))
 save('threshold',R)
