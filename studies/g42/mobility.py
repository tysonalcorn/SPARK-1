"""G42 restricted test hall requirements. SI unless a column says otherwise. No operation."""
from itertools import product
from math import hypot, atan, degrees, radians, sin, cos, sqrt, pi
from pathlib import Path
import csv
R=Path('results');R.mkdir(exist_ok=True)
def save(name,rows):
    with (R/(name+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=[*rows[0],'release'],lineterminator='\n')
        w.writeheader()
        for a in rows:w.writerow({k:(round(v,8) if isinstance(v,float)else v)for k,v in a.items()}|dict(release=0))
if __name__=='__main__':
    # A 2 m straight centerline in a 6 x 3 m cell. No entry, drop, shared route, turn or mixed operation.
    # OEM envelope and traction dimensions from MP-400. All service margins below are hypotheses.
    g=9.80665;r=.075;track=.529;half=track/2
    lane=[]
    for L,B in ((.630,.580),(.630,.660),(.710,.660),(.698,.580)):
        for shift,slip,err in product((0,.025,.050),(.10,.2,.4),(0,.10)):
            sweep=hypot(L/2,half+B/2)+shift # distance from immobilized contact to furthest corner
            worst=half+sweep+slip+err
            lane.append(dict(L=L,B=B,envelope_offset=shift,contact_drift=slip,tracking=err,pivot_R=sweep,
               lateral=worst,side_margin=1.5-worst,end_margin=2-sweep-slip-err,
               geometric_only=int(worst<=1.5 and sweep+slip+err<=2)))
    save('lane',lane)
    # Torque and loading. Independent extreme combinations, no attached cradle or factory brake spec inferred.
    draws=[];supports=[];inertia=[]
    for upper,zu,zb,yu,xu in product((20,40,55,70),(.72,.85),(.21,.32),(.04,.08),(.04,.10)):
        gross=70+upper
        W=g*gross
        X=(70*.020+upper*xu)/gross;Y=(70*.020+upper*yu)/gross
        Z=(70*zb+upper*zu)/gross
        sg=dict(upper_kg=upper,upper_z=zu,base_z=zb,upper_y=yu,upper_x=xu,total_kg=gross,X=X,Y=Y,Z=Z)
        for a,t in product((.3,1.,2.4),(.0,.040,.075)):
            # Four load-bearing caster lines. Erode support for unknown caster trail, tolerances and compliance.
            # Moment envelope is axis-wise, with either sign. Rear or outside edge takes the same worst offset.
            fx=.198-t-X-a*Z/g
            fy=.158-t-Y-a*Z/g
            supports.append(sg|dict(a=a,erosion=t,fore_margin=fx,side_margin=fy,
                static_fore_residual_Nm=fx*W,static_side_residual_Nm=fy*W,positive=int(min(fx,fy)>0)))
        for mass_frac,drag,eta in product((.25,.4,.55),(.015,.03,.055),(.65,.8)):
            a=.30
            # measured load split required later. On the more heavily braked side, allow 15% unloading
            # vs equal halves of the driven share. Forces balance traction and yaw through CG.
            P=gross*a+drag*W
            H=.5*P*(1+Y/half)
            N=.5*mass_frac*W*.85
            tau=H*r
            mot=.95*8*eta
            draws.append(sg|dict(drive_share=mass_frac,drag=drag,efficiency=eta,v=.06,
                motor_rpm=.06*8*60/(2*pi*r),motor_load_Nm=tau/(8*eta),wheel_Nm=tau,
                rated_proxy_Nm=mot,traction_mu=H/N,required_share=2*H/(.60*W*.85),
                wheel_power_W=P*.06,ratio=mot/tau,screen=int(mot>=1.5*tau and H/N<=.60)))
        for v,delay,d,a in product((.06,.10,.25),(.10,.30,.5),(0,.3),(.15,.30)):
            peak=v+delay*d
            inertia.append(sg|dict(speed=v,latency=delay,delay_acc=d,braking=a,
                 stop=v*delay+.5*d*delay**2+peak**2/(2*a),peak=peak,
                 energy_J=.5*gross*peak**2,time_s=delay+peak/a))
    save('support',supports);save('traction',draws);save('stop-demand',inertia)
    # Assembly balance for opposing lateral loads on the stationary robot only, no door credit.
    c=[]
    for m,y,z,F in product((90,110,125,140),(.025,.05),(.5,.6),(0,5,22.2)):
        # A flat held disturbance, acting longitudinally and offset by +-310 mm. This is a requirement only.
        high=F*(1+.310/half)/2;low=F-high
        c.append(dict(m=m,y=y,z=z,F=F,high_N=high,low_N=low,high_wheel_Nm=high*r,opposing_wheel_Nm=low*r,
               least_missing_reaction_Nm=F*(.310-half),adverse_missing_reaction_Nm=F*(.310+half),
               edge_reserve_if_lateral_Nm=m*g*(.158-.040-y)-F*.93))
    save('station',c)
    # Support sensitivity under real path geometry. OEM platform body dimensions, bumper and scanner allowances open.
    q=[]
    for label,L,B,H,m,payload in [('MP400',590,559,411,70,100),('RB1',500,500,251,30,50),('LD60',698,500,383,62,60),('LD90',698,500,383,62,90),('LD250',969,720,380,148,250)]:
        for upper in (20,40,55,70):
            for offset in (0,16.6):
                q.append(dict(base=label,length=L,width=B,height=H,m=m,payload=payload,upper=upper,pack_sensitivity=offset,
                    loaded=m+upper+offset,payload_margin=payload-upper-offset,margin_to_110=110-m-upper-offset,
                    space_length=630-L,space_width=580-B,
                    crown_without_trim=1219-208+H,post_without_plate=865-H))
    save('compare',q)
    print('mobility',len(lane),len(supports),len(draws),len(inertia),len(c),len(q))
