# SPDX-License-Identifier: MIT
"""Residual-yaw and independent parking requirements, with no single-system approval."""
from core import *
g=9.80665
def screen(p=''):
    out1=[];out2=[]
    
    for r in data(p+"brake"):
        if r['live']=='both':continue
        s=(1 if r['live']=='L' else -1)
        f=float(r['availableL'])+float(r['availableR'])
        m,x,y,z,mu,q,P=[float(r[k])for k in ('mass','x','y','z','friction','decel','contact')]
        W=m*g
        H=W*(q+.02)+P
        Q=float(r['side_reaction'])
        axial=(1-float(r['front_room'])/378)
        # Optimistic if both front tires combine their lateral capacity. Pessimistic if entirely absent.
        smax=mu*W*(1-axial)
        used=math.sqrt(max(0,f*f-H*H))
        lat=min(mu*W*axial-f+used,smax)
        out1.append(dict(idx=r['index'],x=x,y=y,decel=q,applied=P,mu=mu,branch=r['load_split'],live=r['live'],
                          H=H,required_lat=Q,available_lat=lat,
                          recover_if_slip=int(f>=H and lat>=Q),unresolved_yaw_Nm=max(0,Q-lat)*.378))
        if r['live']!='L' or r['load_split']!='proportional':continue
        # Separate wheel-end parking pair. Need split force satisfying translation & yaw, not static gear backdrive.
        t=max(float(r['needL']),float(r['needR']))*.07
        a=(176-x)/z
        b=mu*(x+202)/378
        # Fully locked two fronts only. If mu*z >= wheelbase, use all normal as absolute bound.
        lock=min(mu,b/(1-mu*z/378))if mu*z<378 else mu
        out2.append(dict(idx=r['index'],mass=m,x=x,y=y,decel=q,contact=P,mu=mu,per_side=t,proof2=2*t,
            level_tip_g=a,front_lock_g=lock,tip_before_slide=int(lock>a),reaction90_N=90/.07,ground_cap=mu*W*axial,
            both_Miki_weight=2.4,delta_after_2kg_reserve=.4,miki_pair_W=38.8))
    save(p+"lateral",out1);save(p+"park",out2)
if __name__=='__main__':screen()
