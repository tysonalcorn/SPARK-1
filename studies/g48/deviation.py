# SPDX-License-Identifier: MIT
"""Alternative folded index test. The G46 rotor and case are fused into a single gauge."""
from core import *
def screen():
    vehicle=read_gauge('vehicle')
    rows=[];joints=[];stats=[]
    moving={i:q for i,q in vehicle.items() if i.startswith(('V25_','G46_hi','G46_lo','G46_output','G46_channel','G28_F_','G28_E_','G28_W_','G28_P_','trim_forearm','bezel_arm','bezel_bar','G44_','G23_bridge')) and i!='G44_USB_grip'}
    static={k:s for k,s in vehicle.items()if k not in moving}
    b=bounds('vehicle')
    for a in [0,-.25,-.50,-.75,-1,-1.25,-1.50,-1.75,-2]:
        changed={k:q.rotate((-12.6,0,930),(-12.6,1,930),a) if a else q for k,q in moving.items()}
        limits={k:dims(q)for k,q in changed.items()}
        n=0;hits=[]
        for k,t in changed.items():
            for i,s in static.items():
                if not bb(limits[k],b[i],1e-5):continue
                v=intersect(t,s)
                if k.startswith('G46_output') and i=='G46_HJ2_90':
                    joints.append(dict(angle=a,bolt=k,body=i,combined_gauge=v));continue
                n+=1
                rows.append(dict(angle=a,part=k,body=i,mm3=v,hit=int(v>1e-5)))
                if v>1e-5:hits.append(k+'/'+i)
        print(a,len(moving),n,len(hits),hits[:3],flush=True)
        stats.append(dict(angle=a,bodies=len(moving),stationary=len(static),checked=n,hits=len(hits),
            gap_sleeve=changed['G46_lo'].distance(static['S25_sleeve']),gap_handle=changed['G46_lo'].distance(static['G44_USB_grip']),
            low=min(q[1] for q in limits.values()),bottom=min(q[2]for q in limits.values())))
        if a==-1.0:export('index_minus_one',changed)
    save('index_scene',stats);save('index_collisions',rows)
    if joints:save('index_motor',joints)
if __name__=='__main__':screen()
