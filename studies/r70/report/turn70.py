# SPDX-License-Identifier: MIT
"""S65 exceptional opening and G69D fixed-wheel scrub. Body-coordinate equilibrium only."""
from pathlib import Path
from math import radians,cos,sin,hypot,copysign
import csv,sys
def rows(i,n):
    with (Path(sys.argv[i])/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def eq(x,y):assert abs(x-float(y))<1e-5,(x,y)
s=rows(1,'exception')
parts=rows(1,'summary')
p=rows(2,'path')
env=rows(2,'envelope')
kg=float(next(r for r in rows(3,'loadout') if r['architecture']=='parallel' and r['option']=='screen')['total_kg'])+float(next(r for r in parts if r['scope']=='lever')['net_kg'])
assert len(s)==189 and len(env)==30 and len(p)==3
records=[]
for old,row in zip(s[68:],s[69:]):
    theta=radians(float(row['heading']))
    delta=theta-radians(float(old['heading']))
    # Body motion projected on longitudinal and lateral unit vectors at midpoint.
    dx=float(row['X'])-float(old['X'])
    dy=float(row['Y'])-float(old['Y'])
    longitudinal=cos(theta-delta/2)*dx+sin(theta-delta/2)*dy
    lateral=cos(theta-delta/2)*dy-sin(theta-delta/2)*dx
    records.append((row,delta,longitudinal,lateral))
assert len(records)==120
for row in p:
    v=float(row['mm_s'])
    total=sum(abs(dx)+226.7*abs(a)for _,a,dx,y in records)
    swing=sum(abs(dx)+226.7*abs(a)for r,a,dx,y in records if r['phase']=='swing')
    eq(total/v,row['path_min_s']);eq(swing/v,row['open_min_s'])
    for off,n in [(176,'front'),(-198,'rear'),(-11,'mid_abs')]:
        eq(sum(abs(y+off*a)for _,a,dx,y in records),row[n])
    print('At %.0f mm/s ideal opening %.4f s, front and rear scrub %.3f and %.3f mm'%(v,swing/v,float(row['front']),float(row['rear'])))
for r in env:
    eq(kg,r['kg'])
    vals=[]
    for k,delta,dx,dy in records:
        angle=radians(float(k['angle'])-float(k['heading']))
        u=float(r['vertical']) if float(k['press'])>0 else 0
        x=348+100*cos(angle)
        y=-263+100*sin(angle)
        z=930-80*sin(radians(float(k['press'])))
        f=22.2 if k['phase']=='swing' else 0
        X=f*cos(angle);Y=f*sin(angle)
        # Sum all moments in N mm. External contact reaction vertical is positive.
        weight=kg*9.80665
        normal=weight-u
        front=((18.63121117+24)*weight-x*u+z*X+198*normal)/374
        left=((-30.54707477-24)*weight-y*u+z*Y+226.7*normal)/453.4
        active=r['op']=='moving'
        slip=copysign(float(r['scrub'])*normal/4,delta) if active and abs(delta)>1e-9 else 0
        turn=x*Y-y*X-374*2*slip+11*Y
        req=(copysign(.07*normal,dx) if active and abs(dx)>1e-5 else 0)-X
        torque=ratio=0
        for hand,share,mu in [(1,left,float(r['muL'])),(-1,normal-left,float(r['muR']))]:
            push=(req+hand*turn/226.7)/2
            for a,n in [(1,front),(-1,normal-front)]:
                N=share*n/normal
                # In a one-out envelope the other wheel could carry all side force.
                tangent=abs(push)*(1 if r['op']=='halt_3' else n/normal)
                torque=max(torque,.1125*tangent)
                ratio=max(ratio,1.5*hypot(tangent,Y/4+a*slip)/(mu*N))
        vals.append((torque,ratio))
    eq(max(q[0]for q in vals),r['peak'])
    eq(max(q[1]for q in vals),r['peak_ratio'])
    eq(sum(q[1]<=1 for q in vals),r['ok'])
    if r['op']=='moving' and float(r['vertical'])==22.2 and float(r['muL'])==.6:
        print('At scrub %s and right grip %s, peak %.3f Nm, grip %s/120'%(r['scrub'],r['muR'],float(r['peak']),r['ok']))
print('30/30 envelopes matched for %.3f kg parallel comparator. Reactions refer to separate slice equilibria.'%kg)

