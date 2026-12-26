# SPDX-License-Identifier: MIT
from core import *
def centroid(b):
    c=b.Center()
    return complex(c.x,c.z)
def finalize():
    d=read_gauge('vehicle')
    p=read_gauge('panel')
    ref=load44('revised_tray0')
    jaw=read_gauge('tray_pair')
    a,b=centroid(d['G44_hi']),centroid(d['G44_lo'])
    u=(a+b)/2
    deg=degrees(atan2((a-b).imag,(a-b).real))
    print(deg,abs(a-b))
    repl={};rows=[]
    for s,k in [(1,'hi'),(-1,'lo')]:
        old=d['G44_'+k]
        prev=move(ref[k],centroid(ref[k]),centroid(old),deg)
        print(k,ext(prev),ext(old),old.Volume()-intersect(prev,old))
        assert abs(old.Volume()-intersect(prev,old))<.001
        repl['G46_'+k]=move(jaw[k],centroid(ref[k]),centroid(old),deg)
        for j,sign in [('add',1),('remove',-1)]:
            t=[old,repl['G46_'+k]][int(sign>0)]
            c=t.Center()
            rows.append(dict(id=j+k,g=t.Volume()*1.27*.001*sign,x=c.x,y=c.y,z=c.z,fixture=0))
    save('jaw_mass',rows)
    rest={k:v for k,v in d.items()if not k.startswith('J24_door') and k not in ['G44_hi','G44_lo']}
    close={r['id']:rest[r['id']]for r in data('vehicle') if r['id'] in rest and bb(tuple(map(float,r['bounds'].split())),(138,-280,480,265,-240,600))}
    checks=[]
    compare('parked',repl,close,checks,True)
    save('jaw_fit',checks)
    w=rest|p|repl
    lookup={r['id']:r['bounds']for r in data('vehicle')}
    save('parked',[dict(id=k,bounds=lookup[k]if k in lookup else ext(t))for k,t in w.items()])
    cq.Compound.makeCompound(list(w.values())).exportBrep(str(out/'parked.brep'))
    print('readback',len(read_gauge('parked')))
if __name__=='__main__':finalize()
