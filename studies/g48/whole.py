# SPDX-License-Identifier: MIT
"""Add lower posts and underbody missing from the localized upper service comparison."""
from service import *
def walk():
    v=read_gauge('vehicle')
    pooled=set(bounds('neighbors'))|set(bounds('installed'))
    bbv=bounds('vehicle')
    body={i:t for i,t in v.items() if i not in pooled}
    records=[];coverage=[]
    for side,s,d in [('D',1,60),('U',-1,0)]:
        f,w,r=bench(d)
        # local outward mirror to global coordinates. Also test receiver pair internally at dock.
        compare(side+'-internal',f|w|r,{},records,True)
        car={i:v[i]for i in bounds('hardware') if i.startswith(side+'_') and any(t['id']==i and t['group']=='car' for t in data('hardware_mass'))}
        for stage,m,steps in [('dock',f|w,[220,106,45,12,3,0]),('guide',r,[225,100,35,3,0]),('draw',w|{i:flip(t,s)for i,t in car.items()},[0,5,20,45,60,90,128,151,169,195,220,240])]:
            for a in steps:
                label=side+'_'+stage+str(a)
                shapes={i:flip(t.translate((0,a,0)),s)for i,t in m.items()}
                shapesbounds={i:dims(t) for i,t in shapes.items()}
                near={i:t for i,t in body.items()if any(bb(bbv[i],q,1e-6)for q in shapesbounds.values())}
                hit=compare(label,shapes,near,records)
                coverage.append(dict(label=label,objects=len(shapes),excluded_body=len(body),near=len(near),hits=len(hit)))
    save('receiver_whole',records);save('underbody',coverage)
if __name__=='__main__':walk()
