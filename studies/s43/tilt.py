"""Detect contact onset on central keepers. Leave true roll/compound loss and foundation strength on hold."""
from coupons import *
p={a:readin(D/(a+'.csv'),D/(a+'.zip')) for a in ['corner43','panel43']}
t=[]
for key,part in [('corner43','railA'),('panel43','sample230')]:
    b=p[key]
    for ang in [-15,-9,-6,-4,-2,-1,1,2,4,6,9,15]:
        y=20 if ang<0 else 0
        v=b[part].rotate((0,y,0),(230,y,0),ang)
        test(t,'roll '+part,str(ang),v,{k:q for k,q in b.items()if k in ('bolt0','washer0','bolt1','washer1','bolt2','washer2')})
b=p['corner43']
for k in ['nutA','nutB']:
    # Keeper #0 station is x24, right edge x28. A slot nut 25..35 cannot enter from the near end after it.
    d=0 if k=='nutA' else 1
    for side in (-1,1):
        for a in [0,1,5,8,15,25,45,80,104,155,193,205]:
            delta=[0,0,0];delta[d]=a*side
            test(t,'nut feed '+k,str(a*side),b[k].translate(tuple(delta)),{n:w for n,w in b.items()if n.startswith('bolt')and n[-1].isdigit()})
for ang,off in product((0,.25,.5,1,2.5),[0,.05,.1]):
    v=screw().rotate((30,24.5,10),(31,24.5,10),ang).translate((0,.25,off))
    test(t,'entry tilt '+str(ang),str(off),v,{k:b[k] for k in ['angle','railA','nutA']})
# With all 3 transverse bolts in place, is the slot still accessible from either end?
a=p['panel43']
for n,v in a.items():
    if n.startswith('spacer_nut_'):
        for end in (0,1):
            sign=-1 if not end else 1
            mid=bb(v)[0]+4.5
            for j,x in enumerate([24,115,205]):
                if sign*(x-mid)>0:
                    test(t,'slot access through '+str(j),n,v.translate((x-mid,0,0)),{k:w for k,w in a.items()if k=='bolt'+str(j)})
save('tilt',t);counts(t)
# The original stay screws are radial, never part of a raised unit. Include installed guard pins as a contrast.
z=readorder(D/'paired-body.zip')
o=[]
b={k:q for k,q in z.items()if bb(q)[5]>880 and bb(q)[2]<971}
for k,v in b.items():
    if not k.startswith('L20-G2_M3'):continue
    s=1 if bb(v)[0]>0 else -1
    y,h=(bb(v)[1:3]+bb(v)[4:6])/2
    for stage in ('late','pins absent'):
        tar={j:q for j,q in b.items()if j!=k and (stage=='late' or not j.startswith('L20-G2_pin'))}
        for dia in [3.2,6.4]:test(o,stage+' driver '+str(dia),k,rod((s*123.51,y,h),(s,0,0),dia,185),tar)
        for d in [.25,2,5,10,24,42,48,60]:
            test(o,stage+' M3 translation '+str(d),k,v.translate((d*s,0,0)),tar)
save('radial',o);counts(o)

