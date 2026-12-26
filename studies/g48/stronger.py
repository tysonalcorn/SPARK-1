# SPDX-License-Identifier: MIT
"""Alternative keeper with wider bending section and access study. Not in the installed ledger."""
from core import *
def b():
    v=read_gauge('keeper');q={};rec=[];l=[]
    for s,tag in [(1,'L'),(-1,'R')]:
        x=25.2
        k=tag+'backup_'
        t=cub(x-20,x+20,105.2,110,16,68)
        xtra=cq.Workplane(obj=t).edges('|Y').fillet(6).val()
        p=flip(v[k+'plate'],s).fuse(xtra).clean().cut(cy(x,104,42,6.6,9))
        for z in [22,62]:
            p=p.cut(cy(x,104,z,5.1,5.2),cy(x,108,z,3.3,9))
        q[k+'plate']=flip(p,s)
        q[k+'inboard']=flip(bolt(x,-105.2,42,6,35,7,9,10).mirror('XZ'),s)
    compare('option',q,{k:t for k,t in v.items()if k not in q},rec,True)
    assembly('deep',q);save('deep_fit',rec)
    change=sum((t.Volume()-v[k].Volume())*7.85e-6 for k,t in q.items())
    for F,web in product([500,1000,1670,2505,3340],[40,26.8]):
        T=1.5*F*99/20
        stress=1.5*(12000+T)*26.3/(web*100)
        l.append(dict(N=F,width=web,kg_delta=change,gap=2.2,head_load=12000+T,stress=stress,minimum_yield2=2*stress,
            m6_ligament=6-5.1,m6_through=6-3.3))
    save('deep_bounds',l)
if __name__=='__main__':b()
