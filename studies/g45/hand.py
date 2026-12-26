# SPDX-License-Identifier: MIT
"""Interchangeable *replacement* jaws. Bench geometry only. No assumed grip."""
from common import *
def jaws():
    src1=load44('revised_tray0')
    tray={}
    for i,key in [(1,'hi'),(-1,'lo')]:
        def rect(u,v,ya,yb,za,zb):
            l,r=sorted([265+i*u,265+i*v]);return cub(l,r,ya,yb,za,zb)
        t=rect(16,24,-276,-250,503,545).fuse(rect(10,17,-274,-252,503,541))
        tray[key]=t.clean().cut(zc(265,-263,501,16,47)).clean()
    # Preserve G44 dedicated docking insert. Two outboard fingers on each jaw capture Y.
    usb={};u=load44('dock_0')
    for i,key in [(1,'hi'),(-1,'lo')]:
        l,r=sorted([137+10*i,137+17*i])
        t=u[key]
        for start in [-279,-250.5]:
            t=t.fuse(cub(l,r,start,start+3.5,516.5,533.5))
        usb[key]=t.clean()
    return src1,tray,u,usb
def check():
    src1,tray,u,usb=jaws()
    checks=[]
    for tag,source,jaws1,obj,openstroke in [('tray',src1,tray,'ordinary',8),('holder',u,usb,'T',5)]:
        ref={k:t for k,t in source.items()if k not in jaws1}
        assembly(tag+'_pair',ref|jaws1)
        assert all(len(t.Solids())==1 for t in jaws1.values())
        compare(tag,jaws1,ref,checks,True)
        compare(tag+'-open',{k:t.translate((openstroke*(1 if k=='hi'else -1),0,0))for k,t in jaws1.items()},ref,checks)
    save('jaw_pairs',checks)
    values=[]
    for key,tag,delta in product(['hi','lo'],['tray','holder'],[-10,-5,-1,-.6,-.5,-.49,-.25,0,.25,.49,.5,.6,1,5,10]):
        obj,jaw=(src1['ordinary'],tray[key])if tag=='tray'else (u['T'],usb[key])
        values.append(dict(key=key,mode=tag,Y=delta,mm3=intersect(jaw,obj.translate((0,delta,0)))))
    save('jaw_drift',values)
    # Attachment and jaw travel unknown. Small offsets cover opening instead of counting coincidence.
    out1=[]
    for tag,ob,j,stroke in [('tray',src1['ordinary'],tray,8),('holder',u['T'],usb,5)]:
        for lift,dx,dy in product([0,10,23,38,46,60],[0,.5,1],[0,1,2]):
            t=ob.translate((dx,dy,0));mm=0
            for k,q in j.items():
                mm+=intersect(t,q.translate((stroke*(1 if k=='hi'else -1),0,lift)))
            out1.append(dict(mode=tag,dX=dx,dY=dy,open_each=stroke,lift=lift,mm3=mm))
    save('jaw_release',out1)
    log=[]
    for radius,x,y,cmd in product([15.5,16,16.5],[0,.5,1],[0,.5,1],[0,.5,1,2,4,6,8]):
        # Along cylinder axis the two conforming faces run 38 mm. Compare the limiting chord.
        diffs=[]
        for yy in [-11+i/20 for i in range(441)]:
            diffs.append((256-yy**2)**.5+cmd-(radius**2-(yy-y)**2)**.5-x)
        log.append(dict(radius=radius,dx=x,dy=y,cmd=cmd,min_gap=min(diffs),conflict=int(min(diffs)<-1e-6)))
    save('jaw_fit',log)
    print('grams, delta tray+USB at PA 1.2',*[round(sum(t.Volume()-ref[k].Volume()for k,t in j.items())*.0012,3)for j,ref in [(tray,src1),(usb,u)]])
if __name__=='__main__':check()
