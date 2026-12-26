"""Deliberate fixture sensitivity tests. No torque or test authorization."""
import math,csv
import numpy as np
from itertools import product
from pathlib import Path
D=Path(__file__).resolve().parent/'results'
def save(k,t):
    with (D/(k+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,list(t[0])+['release'],lineterminator='\n')
        w.writeheader()
        for row in t:w.writerow({a:round(v,7)if isinstance(v,(float,np.floating))else v for a,v in row.items()}|dict(release=0))
E=69000;g=9.80665
# Anti-twist shear and anchor checks. Full eccentric 100 N plus loss of each support in turn.
T=[];W=[]
for tag,x,y,Z in [('plate',130,130,175.3),('post',62,125,208)]:
    pts=list(product((-x,x),(-y,y)))
    for lost,at,theta in product(range(4),range(4),range(360)):
        if at==lost:continue
        f=100*np.array([math.cos(math.radians(theta)),math.sin(math.radians(theta))])
        p=np.array([pt for n,pt in enumerate(pts) if n!=lost],float)
        q=p-p.mean(axis=0)
        dx,dy=np.array(pts[at])-p.mean(axis=0)
        M=dx*f[1]-dy*f[0]
        s=f/3+np.stack([-q[:,1],q[:,0]],axis=1)*M/(q*q).sum()
        assert np.max(np.abs(s.sum(axis=0)-f))<1e-5
        assert abs(np.sum(q[:,0]*s[:,1]-q[:,1]*s[:,0])-M)<1e-5
        R=np.linalg.solve(np.array([[1,*pt]for pt in p]).T,[0,*(f*(865-Z))])
        T.append(dict(plane=tag,lost=lost,at=at,deg=theta,yaw_Nm=M*.001,max_shear=np.linalg.norm(s,axis=1).max(),tension=-min(R)))
    for span in (19,20,22):
        # pitch transfer from the post line applied as a severe moment at one independent column group
        for load in [100,200,500]:
            for n in (1,2,4):
                H=load/n
                F=H*680/span
                W.append(dict(plane=tag,span=span,load=load,posts=n,one_bolt_N=F,equivalent_N=math.hypot(F,math.sqrt(3)*H),
                    proof_N=20.1*970,thread_MPa=F/(.5*math.pi*4.9*13)))
# Retain worst directions by failure and by force point.
worst=[]
for plane,lost,at,field in product(('post','plate'),range(4),range(4),('yaw_Nm','max_shear','tension')):
    if at==lost:continue
    q=[r for r in T if(r['plane'],r['lost'],r['at'])==(plane,lost,at)]
    worst.append(dict(objective=field,**max(q,key=lambda r:abs(r[field]))))
save('twist',worst)
save('endgroup',[q for q in W if q['plane']=='post'])
# Demand screens for the 38.1 square cantilevers. Excludes base compliance, local bearing and thread relaxation.
I=38.1**4/12
area=math.pi*4.9*13/2
flex=[]
for n,push,clear in product((1,2,4),(50,100),(1,2,3)):
    k=3*E*I*n/680**3
    peak=push+math.sqrt(push**2+2*k*push*clear)
    f=peak/n
    T=f*680/20
    flex.append(dict(n=n,push=push,gap=clear,k_N_mm=k,peak_N=peak,bend_MPa=680*f*19.05/I,
         excursion_mm=clear+peak/k,M6_tension=T,thread_mean=T/area,proof_surplus=20.1*970-math.hypot(T,math.sqrt(3)*f)))
save('portal',flex)
# One beam sees the full energy, or one support missing. Uniform vertical contact is not credited.
tests=[]
for key,b,H,L in [('twin',38.1,25.4,460),('central',19.05,25.4,516)]:
    for mass,gap,stroke,support in product((7.227366,10.528505),(1,2,3),(.1,.5,1,2),('simple','lost end')):
        load=2*mass*g*(1+gap/stroke)
        I=b*H**3/12
        lever=L/4 if support=='simple'else L/2+62
        dx=load*L**3/(48*E*I)if support=='simple'else load*lever**3/(3*E*I)
        tests.append(dict(bar=key,mass=mass,gap=gap,stroke=stroke,condition=support,peak=load,proxy_MPa=load*lever*H/2/I,flex_mm=dx))
save('catch',tests)
# Registration in both axes. Local pocket clearance is in addition to the nominal shoulder gap.
register=[]
for dt,error,pattern,play in product((-25,-15,0,15,25),(.02,.05),(.05,.10),(.015,.04)):
    growth=dt*150*(23.6-12.1)*1e-6
    small=.07-growth-error
    large=.07-growth+error+play
    edge=.25-pattern-large*math.sqrt(2)
    register.append(dict(delta_C=dt,fit_error=error,pattern_radial=pattern,play=play,min_gap=small,largest_gap=large,
        first_bore_margin=edge,positive=int(small>0 and edge>0)))
save('registration',register)
# First-stop-only shear with pitch eccentricity. Lower arm 97 for lone active tangent backing.
stop=[]
for moment,horizontal in product((16.77,24,36),(100,200,300)):
    F=horizontal+moment*1000/97
    stop.append(dict(yaw=moment,load=horizontal,shoulder_N=F,average_MPa=F/(2.5*32.10),single_M6_MPa=F/20.1,
        overturn_Nmm=F*12.7,bolt_extra_N=F*12.7/12.7))
save('shoulder',stop)
# Tolerances overlap between nominal tab and nut clearance and head insertion.
r=[]
for x,bias,ang,slot,width,edge in product([10.60,10.65,10.70],[.025,.05,.10],[.1,.25,.5],[5.16,5.26],[9,9.1],[0,.05]):
    # linear distance below comes from measured G41 local deltas near 10.65
    nut=.18617695-.66064*(x-10.65+bias+(width-9)/2)-edge
    head=x-bias-3.05-2.75-4.75
    corner=(slot-5)/2-bias-3*math.tan(math.radians(ang))
    tab=(slot-5)/2-bias-24.5*math.tan(math.radians(ang))
    r.append(dict(axis=x,error=bias,angle=ang,slot=slot,nutwidth=width,flank=edge,head=head,land=nut,corner=corner,tab=tab,fit=int(min(head,nut,corner,tab)>1e-6)))
save('fit-stack',r)
