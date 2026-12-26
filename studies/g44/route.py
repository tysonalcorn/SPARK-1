# SPDX-License-Identifier: MIT
"""Parked arm, actual synthesized centroid. Motive, stopping and stationary load screens are separate cases."""
from core import *
def run():
    data=read((out/'integrated_mass.csv').read_bytes())
    results=[];summary=[]
    a=.166;b=.236;r=.0675;g=9.80665
    for i,t in enumerate(data,1):
        if t['model']!='4WD' or t['berth']!='fixed_centre' or t['load']!='task' or t['pose'] not in ['park','pull_down0.0']:continue
        mass=float(t['mass']);W=mass*g
        x=(float(t['X'])+8)/1000;y=float(t['Y'])/1000;h=float(t['Z'])/1000
        door=t['pose']=='pull_down0.0'
        for warp,mu,lip in product([-.04,0,.04],[.35,.60],([0]if door else [0,3,6.35])):
            F=22.2 if door else mass*.30
            z=1.016 if door else h
            shift=F*z/W+.01*h
            xr=x+shift
            force=F+.01*W
            # Static lever force acts at Y -263, independent inertial braking load through own center.
            stations={j:(force+j*(F*(-.263 if door else y)+.01*W*y)/b)/2 for j in [-1,1]}
            assert abs(sum(stations.values())-force)<1e-6
            N={(s,j):W*((1+s*xr/a)*(1+j*y/b)/4+warp*s*j)for s,j in product([-1,1],repeat=2)}
            assert min(N.values())>0
            u=max(abs(stations[j])*1.5/N[s,j]for s,j in N)
            p=math.sqrt(2*r*lip*.001-(lip*.001)**2)
            torque=1.5*max(N.values())*(p+.055*r)
            draw=1.5*(.055+p/(r-.001*lip)*sum(N[1,j] for j in [-1,1])/W)
            yaw=max(mu*n*abs(j*b-y)for (s,j),n in N.items())
            results.append(dict(row=i,mode='stationary' if door else 'parked_arm',pack=t['pack'],level=t['level'],kg=mass,wheel=t['wheel'],lower=t['bay'],
                 warp=warp,mu=mu,lip=lip,reaction_low=min(N.values()),reaction_high=max(N.values()),mu_one_lost=u,yaw_one_locked=yaw,
                 torque=''if door else torque,draw_mu=''if door else draw,tip_margin_mm=(a-xr)*1000,
                 simple_stop=int(u<=mu and a-xr>.020),flat_lip_test=''if door else int(torque<=23.6 and draw<=mu and a-xr>.020),
                 high_mass=int(mass>110),far_side_newton=stations[1],near_side_newton=stations[-1]))
    save('route',results)
    for name in ('parked_arm','stationary'):
        for mu,lip in product([.35,.6],([0]if name=='stationary'else [0,3,6.35])):
            t=[q for q in results if q['mode']==name and q['mu']==mu and q['lip']==lip]
            z=dict(mode=name,mu=mu,lip=lip,total=len(t),above110=sum(q['high_mass']for q in t),
                ideal_one_lost=sum(q['simple_stop']for q in t),worst_yaw=max(q['yaw_one_locked']for q in t),min_margin=min(q['tip_margin_mm']for q in t),
                hub_only=sum(q['flat_lip_test']for q in t)if name!='stationary'else '',max_torque=max(q['torque']for q in t),max_mu=max(q['draw_mu']for q in t))
            print(name,mu,lip,z['total'],z['ideal_one_lost'],z['hub_only'],z['max_torque'],z['worst_yaw'],z['min_margin'])
            summary.append(z)
    save('route_summary',summary)
if __name__=='__main__':run()
