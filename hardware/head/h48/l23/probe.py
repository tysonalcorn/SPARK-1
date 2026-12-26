"""Rigid access challenges at actual S45 / L23 interface. Not a standard probe set."""
from neck import *
A=unpack('draft')
data=[]
for z,d in [(979.55,2.0),(979.55,2.4),(892.25,2),(892.25,5.5)]:
    target='inner_clamp'if z>970 else'housing'
    for angle in [0,30,45,60,90,135,180,225,270,315]:
        q=rz(cx(41.5 if z>970 else 49,201,0,z,d/2),angle)
        hits=[];touch=vol(q.intersect(A[target]))
        for k,v in A.items():
            if k==target or not overlap(bb(q),bb(v)):continue
            h=vol(q.intersect(v))
            if h>1e-5:hits.append((k,round(h,5)))
        data.append(dict(target=target,z=z,diameter=d,angle=angle,touch_mm3=touch,blocked=len(hits),reaches=int(touch>1e-5 and not hits),details=str(hits),release=0))
    print(target,d,sum(r['reaches']for r in data[-10:]))
    save('probe',data)
