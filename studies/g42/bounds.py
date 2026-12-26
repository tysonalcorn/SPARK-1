"""Restrictions and rejection thresholds for independent review only."""
from mobility import *
Q=[];lat=[];mass=[]
for owner,x,y,z in [('base near',.02,.02,.32),('base worst',.02,.02,.411)]:
    for tag,m,u,v,h in [('no added load',0,0,0,0),('centered dummy',10,.025,.025,.52),('lower module',20,.04,.04,.62),
        ('full challenge',40,.1,.08,.85)]:
        M=70+m
        X=(70*x+m*u)/M;Y=(70*y+m*v)/M;H=(70*z+m*h)/M
        for erosion in (0,.02,.04,.075):
            fx=.198-erosion-X
            fy=.158-erosion-Y
            # retain a 20 mm discretionary edge allowance. Lateral and forward extremes tested independently.
            thresh=(min(fx,fy)-.020)*9.80665/H
            Q.append(dict(base=owner,upper=tag,total=M,X=X,Y=Y,H=H,erosion=erosion,fore=fx,side=fy,
                max_axis_accel=thresh,edge_0_30=min(fx,fy)-.3*H/9.80665,edge_2_40=min(fx,fy)-2.4*H/9.80665))
        for v0,dly,ad,dec in product([.06,.1],[.10,.30,.5],[.3,2.4],[.15,.30]):
            vf=v0+dly*ad
            s=v0*dly+.5*ad*dly*dly+vf**2/(2*dec)
            lat.append(dict(base=owner,upper=tag,total=M,v0=v0,dly=dly,drive_accel=ad,decel=dec,peak=vf,
                   required_m=s,slip_budget=.20-s,linear_energy_J=M*vf**2/2))
save('restriction',Q);save('fault-budget',lat)
# Useful mass allowances. Replace existing lower chassis and remove old battery. Never sum both panel poses.
with (R/'adapter.csv').open()as f:
    fixture=list(csv.DictReader(f))
pad=sum(float(t['g'])for t in fixture if t['id']=='adapter' or t['id'].endswith('_end'))/1000
for gross in (90,110,125):
    for label,kg in [('none',0),('head allowance',5.5)]:
        for pack in (0,16.6):
            mass.append(dict(gross=gross,base=70,plate_and_screws=pad,allowance=label,head=kg,N60_high_board=pack,
                 remaining_for_all_else=gross-70-kg-pad-pack))
save('budget',mass)
# Shop correction to the S42 stop datum. No clamp or friction action is credited. Stop faces replaced by actual
# radial projections. 3.5 mm narrow rib throat is NOT modeled; these are conservative rectangular support planes.
Y=125;Z=(218,415,855);dogs=[(-96,-96),(96,-96),(-96,192),(96,192),(0,-384),(0,-96)]
T=[]
for z0,shift in product((539,544.5,560.5),(-1.6,0,1.6)):
    for j,(y,z)in enumerate(dogs):
        r=26.9875/2
        # Inside posts at 115. For end stops, nearest rib plane along z, x overlap checked separately in phase.py.
        distances=[(abs(z0+shift+z-t)-10-r,t)for t in Z]
        dm,closest=min(distances)
        T.append(dict(z0=z0,shift=shift,dog=j,y=y,z=z0+z,nearest_rib=closest,rib_gap=dm,
            inner_post_gap=115-abs(y)-r))
save('dog-reference',T)
