"""Open/close a service sector on S45. Gimbal locked and isolated. Lengths mm."""
from neck import *
D=unpack('joint')
A={k:v for k,v in D.items()if not k.startswith('J23_')}|unpack("shield")
rows=[]
def sweep(i,subject,q,B,d=0):
 H=[];n=c=0
 for k,v in B.items():
    n+=1
    if not overlap(bb(q),bb(v)):continue
    c+=1;V=vol(v.intersect(q))
    if V>1e-5:H.append((k,round(V,4)))
 if H:print(i,subject,d,H[:3])
 rows.append(dict(quadrant=i,feature=subject,delta=d,considered=n,close=c,clashes=len(H),hits=str(H),release=0))
for i in range(4):
 for j,y in enumerate([-6,6]):
    B={k:v for k,v in A.items()if k!='J24_M4_%d_%d'%(i,j+2)}
    for nm,X0,X1,R in [('head',145.1,175,3.75),('bit',149.1,222,3),('grip',222,305,14),('long',149.1,315,3),('gripfar',315,392,12)]:
        sweep(i,nm+str(j),rz(cx(X0,X1,y,923.8,R),at(i)),B)
 sign=[1,-1,-1,1][i]
 door=A['J24_door'+str(i)]
 others={k:v for k,v in A.items()if k!='J24_door'+str(i)and k not in ['J24_M4_%d_2'%i,'J24_M4_%d_3'%i]}
 candidates={}
 for k,v in others.items():
    x,y,z,X,Y,Z=bb(v)
    if Z<=918 or z>=975.6:continue
    if math.hypot(max(abs(x),abs(X)),max(abs(y),abs(Y)))<119:continue
    candidates[k]=v
 for d in [0,.05,.25,.5,1,2,3,4,6,8,10,12,16,20,24,28,32,38,44,50,56,62,68,74,80,90,100,115,130,145,160,180,200,240,280,320,380]:
    sweep(i,'door',door.translate((sign*d,0,0)),candidates,d)
 save('withdraw',rows)
 print(i,'done',len(rows),flush=True)
