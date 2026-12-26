# SPDX-License-Identifier: MIT
"""Separate L23+S45 post comparison. Retain panels, radial step then upward service."""
from common import *
PINS['L23']=('SPARK-1-L23-review.zip','8f179f7dfc2cd6c3b3b28d25509107801c27d863435cb094469953fda76aac39')
def test():
    alt=package('L23');v=models(alt.read('draft.zip'))
    assert len(v)==2013
    groups={cleanup(r['id']):r['group'] for r in read(alt.read('L21-mass.csv'))}
    rest={k:t for k,t in v.items()if k!='crown'and groups.get(k)!='upper' and not k.startswith(('split','J23_low','J23_high'))}
    # Broad sorting restricted to Z above the bottom of every shell.
    bounds={k:dims(t)for k,t in rest.items()}
    hold={k:b for k,b in bounds.items()if b[5]>=893.99}
    rec=[];logs=[];posed={}
    for i in range(4):
        h='J23_shell'+str(i)
        angle=atan2((111,111,-111,-111)[i],(76,-76,-76,76)[i])
        for a,z in ([(0,0),(1,0),(4,0),(8,0),(12,0),(15,0),(40,0)]+[(r,t)for r in (0,8)for t in [2,8,17,25,35,46,62,80,95,120]]):
            q=v[h].translate((a*cos(angle),a*sin(angle),z))
            if z==62 and a==8:posed[h]=q
            box0=dims(q)
            bad=[]
            for k,b in hold.items():
                if k==h or not bb(box0,b):continue
                n=intersect(q,rest[k])
                if n>1e-4:bad.append(k)
                rec.append(dict(index=i,radial=a,up=z,obstacle=k,mm3=n))
            logs.append(dict(index=i,radial=a,up=z,hits=len(bad),blockers=' '.join(bad)))
        print(i,sum(r['hits']>0 for r in logs if r['index']==i))
    save('guard_path',logs);save('guard_neighbors',rec)
    assembly('quarter_poses',posed,False)
if __name__=='__main__':test()
