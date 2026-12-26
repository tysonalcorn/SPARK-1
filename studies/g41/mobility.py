"""Architecture gates only. Parameters describe a required envelope, not any vendor's unreported wheel."""
from math import hypot,sqrt
from pathlib import Path
from itertools import product
import csv
D=Path(__file__).resolve().parent/'results'
def save(k,t):
    with (D/(k+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,list(t[0])+['release'],lineterminator='\n')
        w.writeheader()
        for row in t:w.writerow({a:round(v,7)if isinstance(v,float)else v for a,v in row.items()}|dict(release=0))
g=9.80665;A=.2;b=.238
# Independent front and rear drive on each side. All lengths SI except output headers.
def bracket(W,front,rear,x,y,k):
    u=(2*x-front-rear)/(front-rear)
    v=y/b
    load={(i,j):W/4*(1+i*u+j*v+i*j*k)for i,j in product((-1,1),repeat=2)}
    assert abs(sum(load.values())-W)<1e-5
    assert abs(sum(n*(front if i>0 else rear)for(i,j),n in load.items())-x*W)<1e-5
    assert abs(sum(n*j*b for(i,j),n in load.items())-y*W)<1e-5
    return load
R=.09
fall=[]
# Arrest on flat, or at start of a downward step. A forward leading edge contact
# moves rearward by e, so its moment arm is shorter. All four contacts required.
for h,mu in [(0,.35),(.00635,.35),(.00635,.8),(.0127,.8)]:
    r=R-h;e=sqrt(h*(R+r))
    for y,x,z,k,d,hand,m in product((.05,.08),(-.038,.038),(.50,.60),(-.05,.05),(0,22.2),(-1,1),(76.9,99.16,110)):
        if not d and hand==-1:continue
        W=m*g;a=.30+.02*g
        P=m*a+d
        Y=P*y+d*.310*hand
        X=x+(m*a*z+d*.93)/W+h*z/(2*A)
        N=bracket(W,A-e,-A,X,y,k)
        F={j:.5*(P+j*Y/b)for j in (-1,1)}
        reserve=min(N.values())/W
        for fault in ('none','one front','one rear','one side','all locked'):
            cases=[0]if fault in ('none','all locked')else[-1,1]
            for side in cases:
                low={};high={}
                for (i,j),n in N.items():
                    faulted=j==side and (fault=='one side' or (fault=='one front' and i==1)or (fault=='one rear'and i==-1))
                    arm,rad=(e,r)if i>0 else(0.,R)
                    free=-arm*n/rad
                    lock=n*(mu*rad-arm)/(rad+mu*arm)
                    low[i,j]=lock if fault=='all locked' else free
                    high[i,j]=free if faulted else lock
                # The achievable range for each side is continuous under ideal independent regulation.
                l={j:low[-1,j]+low[1,j]for j in (-1,1)}
                u={j:high[-1,j]+high[1,j]for j in (-1,1)}
                gap=min(min(F[j]-l[j],u[j]-F[j])for j in(-1,1))
                # Remaining yaw at exact longitudinal demand. If impossible, distinguish from a yaw-only failure.
                v0=max(l[1],P-u[-1]);v1=min(u[1],P-l[-1])
                residual=(2*b*max(0,v0-F[1],F[1]-v1))if v1>=v0 else ''
                # Full lock uses the friction-bound approximation only.
                lock_yaw=abs(b*(u[1]-u[-1])-Y)if fault=='all locked'else ''
                fall.append(dict(lip_mm=h*1000,mu=mu,y=y,x=x,z=z,diagonal=k,contact=d,hand=hand,m=m,fault=fault,side=side,
                    P=P,moment=Y,min_fraction=reserve,side_reserve_N=gap,yaw_at_P=residual,
                    lock_N=sum(u.values())if fault=='all locked'else '',lock_residual=lock_yaw,
                    normal_ok=int(reserve>=.03),feasible=int(gap>=0 and reserve>=.03)))
save('four-stop',fall)
summary=[]
for h,mu in [(0,.35),(6.35,.35),(6.35,.8),(12.7,.8)]:
    for y,d,fault in product((.05,.08),(0,22.2),('none','one front','one rear','one side','all locked')):
        a=[q for q in fall if abs(q['lip_mm']-h)<1e-6 and(q['mu'],q['y'],q['contact'],q['fault'])==(mu,y,d,fault)]
        summary.append(dict(lip_mm=h,mu=mu,y=y,contact=d,fault=fault,total=len(a),support=sum(t['normal_ok']for t in a),
           longitudinal=sum(t['yaw_at_P']!=''for t in a),balanced=sum(t['feasible']for t in a),min_normal=min(p['min_fraction']for p in a),
           worst_short_N=max(0,-min(t['side_reserve_N']for t in a))))
save('stop-summary',summary)
travel=[];legacy=[]
for R,h in product((.09,.10),(.00635,.0127)):
    e=sqrt(h*(2*R-h));r=R-h
    for x,y,z,k in product((-.038,.038),(.05,.08),(.5,.6),(-.05,.05)):
        W=110*g
        N=bracket(W,A+e,-A,x-h*z/(2*A)-.055*z,y,k)
        F=.055*W
        for mode in ('distributed','one edge takes drag'):
            required=[];torque=[]
            for (i,j),n in N.items():
                if n<=0:continue
                X=.055*n if mode=='distributed' else F if i>0 else 0
                t=n*e+X*r if i>0 else X*R
                required.append(t/(r*n-e*X) if i>0 and r*n>e*X else X/n if i<0 else 999.)
                torque.append(t*1.5)
            travel.append(dict(R=R,h=h,x=x,y=y,z=z,k=k,mode=mode,min_fraction=min(N.values())/W,
                worst_mu=max(required),factored_Nm=max(torque),support=int(min(N.values())>=.03*W),
                contact_ok=int(min(N.values())>=.03*W and max(required)<=.8)))
    c=(.8*r-e)/(r+.8*e)
    W=110*g
    for f in (.55,.6,.7):
        high=.5*W*(f+.05/b);low=f*W-high;F=.055*W
        legacy.append(dict(R=R,h=h,front_share=f,lower=.05/b+.11/c,mu_edge=(low*e+r*F)/(r*low-e*F),
            factored_proxy=1.5*(high*e+F*R),gap_sag_mm=1000*(R-sqrt(R*R-(.03175/2)**2))))
save('four-climb',travel);save('two-reference',legacy)
# Passive arrest counterexample on ordinary flat route. Four contacts. One brake open with
# grounded wheel. Pick a lower bound from three-brake deceleration, with ±15% torque variation.
# Compute no-slip first, reject saturating cases explicitly. Do not transfer ideal active results.
R=.09;mu=.35
Tmin=110*(.30+.02*g)*R/3
Tname=Tmin/.85
P=[]
wheels=list(product((-1,1),repeat=2))
for m,y,x,z,k in product((76.9,99.16,110),(.05,.08),(-.038,.038),(.50,.60),(-.05,.05)):
    for loss in wheels:
        other=[w for w in wheels if w!=loss]
        for flags in product((-.15,.15),repeat=3):
            brake={w:Tname*(1+dv)/R for w,dv in zip(other,flags)}
            H=sum(brake.values());a=H/m-.02*g
            M=sum((j*b-y)*f for (i,j),f in brake.items())
            N=bracket(m*g,A,-A,x+H*z/(m*g),y,k)
            margin=min(mu*N[w]-f for w,f in brake.items())
            # Maximum nominal brake that keeps this *reaction vector* below first slip.
            ceiling=min(mu*N[w]*R/(1+dv)for w,dv in zip(other,flags))
            P.append(dict(m=m,y=y,x=x,z=z,k=k,lost_front=loss[0],lost_left=loss[1],pattern=''.join('+'if v>0 else '-'for v in flags),
                brake=Tname,ceiling=ceiling,decel=a,residual_Nm=M,min_mu_reserve=margin,min_normal=min(N.values())/(m*g),
                support=int(min(N.values())>=.03*m*g),adhesion=int(margin>=-1.e-6),yaw_balanced=int(abs(M)<1.e-5)))
save('passive',P)
# Closed-form opposing bounds one particular fore/aft and weight case. Three surviving wheels see
# a common high torque during one failure. Demand sets lower bound at three low torques in another.
A0=[]
for m,y,x,z,k in product((76.9,99.16,110),(.05,.08),(-.038,.038),(.50,.60),(-.05,.05)):
    W=m*g
    # N for lightly loaded right-rear corner. Keep this wheel active, lose any other brake.
    # 1.15*T/R <= mu W/4*(1-x/A-3*1.15*T*z/(A*R*W)-y/b+k)
    cap=R/1.15*mu*W/4*(1-x/A-y/b+k)/(1+3*mu*z/(4*A))
    lower=m*(.3+.02*g)*R/3/.85
    A0.append(dict(m=m,y=y,x=x,z=z,k=k,constant_floor=lower,no_slip_ceiling=cap,margin=cap-lower))
save('passive-window',A0)
