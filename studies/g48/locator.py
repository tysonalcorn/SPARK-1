# SPDX-License-Identifier: MIT
"""Optional matched locator overlay. Keep detached pending supplier tolerances."""
from service import *
def study():
    v=read_gauge('hardware')
    added={};check=[];cases=[];events=[];cm=[]
    for p,sg,d in [('D',1,60),('U',-1,0)]:
        Y=328-d; inv=lambda t:flip(t,sg)
        f,w,r=bench(d)
        head=w['crosshead']
        q={}
        for j,x in enumerate([-121,89]):
            name=p+'_strap'+str(j)+'1'
            a=inv(v[name])
            a=a.fuse(cy(x,Y+7,277,5,3)).clean().cut(cy(x,Y+6,277,3,6))
            cut=cy(x,Y+6,277,5.15,4.5)if not j else cq.Workplane('XZ',origin=(x,Y+10.5,277)).slot2D(11.5,10.30).extrude(4.5).val()
            head=head.cut(cut)
            q[name]=a
            k=p+'_guide'+str(j)
            guide=inv(v[k])
            # shorten the protruding rear stops, keep cheek and internal lips at their datums
            section=cub(-183,-144,171,171.5,210.5,230) if not j else cub(189,246,171,171.5,210.5,230)
            q[k]=guide.cut(section).clean()
        v2={k:inv(t)for k,t in v.items()if k.startswith(p+'_')and k not in q}
        w['crosshead']=head
        checks=[]
        compare(p+'pilot',q|w,v2,check,True)
        for k,t in q.items():
            b=inv(t)
            added[k]=b
            cm.append(dict(id=k,kg=(b.Volume()-v[k].Volume())*2.7e-6))
        added[p+'_fixture_head']=inv(head)
        for shift in [0,.10,.149,.16,.25]:
            b=head.translate((shift,0,0))
            mm=sum(intersect(t,b)for k,t in q.items()if 'strap'in k)
            cases.append(dict(side=p,x=shift,mm3=mm,hit=int(mm>1e-5)))
        # Stop contact and squaring during the final millimetres. The screw is static while locking.
        # pitch/roll must already be removed by an independent support.
        for bearing,dx,err,bias in product([0,.10,.20,.35,.50,.75],[0,.10,.16],[.1,.35],[0,.15]):
            ym=math.atan(bearing/210)
            tip=(211.5+dx)*sin(ym)
            slot=.15-dx
            events.append(dict(side=p,diff=bearing,lateral=dx,stack=err,axial=bias,yaw=degrees(ym),
                rear=1-err-tip-bias,front=1-err-tip-bias,pilot=slot,passive_geometry=int(slot>0 and 1-err-tip-bias>0)))
    save('index_fit',check);save('index_offset',cases);save('yaw_limit',events);save('index_mass',cm)
    assembly('locator',added)
if __name__=='__main__':study()
