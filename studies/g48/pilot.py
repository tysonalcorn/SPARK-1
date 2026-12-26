# SPDX-License-Identifier: MIT
"""P option. Shop-machined one-piece keeper register and mating flange. Geometry only."""
from core import *
def pilot():
    v=read_gauge('keeper');p={};rec=[];mis=[];lab=[]
    for tag,s in (('L',1),('R',-1)):
        k=tag+'backup_';x,z=25.2,42
        plate=flip(v[k+'plate'],s)
        outer=flip(v[k+'stub'],s)
        inner=cy(x,115.2,z,13,9.7).fuse(cy(x,124.9,z,10,3.3))
        # Clear the same through hole for the shank, do not assign an M12 thread to the plate.
        b=plate.fuse(inner).cut(cy(x,108,z,6.6,23)).clean()
        body=outer.cut(cy(x,114,z,14,11.2),cy(x,124,z,10.2,4.7)).clean()
        assert len(b.Solids())==len(body.Solids())==1
        p[k+'plate']=flip(b,s)
        p[k+'stub']=flip(body,s)
        p[k+'inboard']=flip(bolt(x,-109.2,42,6,40,12,9,10).mirror('XZ'),s)
        wall=flip(v[tag+'wall'],s)
        for dx in [0,.1,.149,.16,.199,.21,.3]:
            c=b.translate((dx,0,0))
            mis.append(dict(side=tag,dx=dx,cheek=intersect(c,wall),flange=intersect(c,body),
                breakout=intersect(c.translate((0,.05,0)),wall)))
    assembly('pilot',p)
    whole=read_gauge('vehicle')
    original={k:t for k,t in whole.items()if k not in p}
    compare('P-install',p,original,rec,True)
    # Parts rotated with the parent cheek before the D24 items and before the backup wheel.
    for side,s in [('L',1),('R',-1)]:
        k=side+'backup_'
        local={side+'wall':v[side+'wall'],k+'stub':p[k+'stub']}
        for dy in [25,16,13,12,10,5,3,1,.5,.1,0]:
            compare('seat_'+str(dy),{'pilot_'+side:p[k+'plate'].translate((0,-dy*s,0))},local,rec)
    save('pilot_fit',rec);save('pilot_offset',mis)
    delta=sum((t.Volume()-v[k].Volume())*7.85e-6 for k,t in p.items())
    for f in [500,1000,1670,2505,3340]:
        t=12000+1.5*f*99/20
        # Screen the web away from shoulder and nominal step shear separately.
        # Net diameter strip through the boss. Repeat without any effective-depth credit.
        for b,h in [(26-13.2,15.7),(40-13.2,6)]:
            sig=1.5*t*26.3/(b*h*h)
            tau=t/(math.pi*26*6)
            vm=hypot(sig,math.sqrt(3)*tau)
            lab.append(dict(N=f,net=b,h=h,kg_delta=delta,bolt=t,engaged_mm=20.5,strip=sig,step_shear=tau,
             equivalent=vm,min_yield_at_2=vm*2,seat=t/(math.pi*(18**2-13.2**2)/4),
             thread_avg=t/(.5*math.pi*10.1*20.5),spigot_pressure=f/(3*20)))
    save('pilot_strength',lab)
if __name__=='__main__':pilot()
