# SPDX-License-Identifier: MIT
from core import *
x=176;z=62.5;y=200
def gfs():
    # Page 35, BLV-R. Cable outlet projection only, no plugs or lead credit.
    st=cub(x-45,x+45,y-65.2,y,z-45,z+45).fuse(cy(x,y,z,25,4)).cut(cy(x,y-68,z,10,74))
    for xx,zz in product([-1,1],repeat=2):
        st=st.cut(cy(x+xx*52/2**.5,y-67,z+zz*52/2**.5,4.25,75))
    return {'gear':st.clean(),'offset':cub(x-45,x+45,y-55.2,y-2,z+45,z+135),
            'B100':cub(x-45,x+45,y-143.2,y-55.2,z+45,z+135),
            'cable':cub(x+45,x+59,y-103,y-70,z+90-13.5,z+90+13.5),
            'GTHN':cy(x,216,z,62.5,40).cut(cy(x,215,z,10,42)),
            'stub':cy(x,y-65,z,10,121).fuse(cy(x,y+4,z,15,12)).clean()}
# On the 140 mm wheel use a 25 mm seat, mount and material held pending approval.
def test():
    v=read_gauge('low')
    rest={k:t for k,t in v.items()if not k.startswith(('LA_','RA_','LF_','RF_'))}
    pieces=gfs()
    assembly('offset',pieces)
    records=[];summary=[]
    for a,s in product([0,45,90,-45,-90],[1,-1]):
        group={k:flip(t.rotate((x,0,z),(x,1,z),a),s) for k,t in pieces.items()}
        hits=compare(str((a,s)),group,rest,records,True)
        z0=min(dims(t)[2]for t in group.values())
        summary.append(dict(s=s,rotation=a,ground=z0,plate_crossings=' '.join(h for h in hits if h.endswith("wall")),hits=len(hits),objects=' '.join(hits)))
    save('offset_probes',records);save('offset_fit',summary)
if __name__=='__main__':test()
