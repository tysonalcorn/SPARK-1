"""Qualification bounds. No real forces or heating measured."""
from math import pi,radians,sin,cos,exp
from itertools import product
from pathlib import Path
import csv
def load(n):return list(csv.DictReader(open(n+'.csv')))
def save(n,a):
 with open(n+'.csv','w')as f:
    w=csv.DictWriter(f,list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
k=[]
for id,d,pitch,n,L,grip,room,tol,tip in [('guard',4,.7,16,14,4.5749094,12,.9,2),('stay',5,.8,4,20,7.2,16,.9,2),('brake',4,.7,3,12,6,8,.3,2),('case',4,.7,6,18,12,8,.3,2),('bridge',2,.4,4,10,4,9,.3,2),('outer',3,.5,8,12,3,16.2,.3,2),('inner',4,.7,8,14,3.8,12.7,.3,2)]:
    g=L-grip
    k.append(dict(id=id,diam=d,qty=n,L=L,pitch=pitch,grip=grip,nominal_entry=g,bilateral_sum=tol,min_full=g-tol-tip*pitch,min_turns=(g-tol-tip*pitch)/pitch,max_tip=g+tol,ideal_root_left=room-g-tol,release=0))
save('fasteners',k)
k=[]
for axial,tilt,radial,error in [(.15,.10,.2,.10),(.30,.15,.3,.15),(.45,.2,.5,.25),(.75,.35,1,.4)]:
    u=axial+47.6*sin(radians(tilt))
    k.append(dict(axial=axial,tilt=tilt,radial=radial,error=error,stiff_open=1+u,stiff_closed=1-u,lip_min=1.2-u,hook_radial=1.2-radial,hook_overlap=4.9-radial,rim=2.1-axial-150*sin(radians(tilt))-error,
        seam_small=2*120.5*sin(radians(.27))-2*error,seam_wide=2*149.5*sin(radians(.27))+2*error,split=1.30-2*error,release=0))
save('limits',k)
r=load('bearing')[-1];F=float(r['axial']);pitch=float(r['M'])
k=[]
for gap,travel,b in product((1.2,1.65),(.1,.25,.5,1),(10,25,60)):
    peak=2*F*(gap+travel)/travel
    R=peak+pitch/.082
    # 2.7 and 1.9 thick annular lips, translated to uncoupled cantilever strips
    k.append(dict(gap=gap,crush_mm=travel,sector_mm=b,F=F,E_to_contact_J=F*gap/1000,peak_N=peak,local_N=R,upper_MPa=6*R*(45.5-41.85)/(b*2.7**2),lower_MPa=6*R*(41.85-37.9)/(b*1.9**2),release=0))
save('arrest',k)
# Elastic thick cylinder sensitivity for an assumed uniform contact. Unknown hub tooth roots and compliance.
k=[]
for outer,interference,mu in product((21.5,23,27),(.012,.035,.060),(.04,.10)):
    r=20;a=17;L=13
    K=(r*r+a*a)/(r*r-a*a);J=(outer**2+r*r)/(outer**2-r*r)
    p=interference*210000/(2*r*(K+J))
    k.append(dict(outer_r=outer,interference_mm=interference,mu=mu,p_MPa=p,shaft_inner_hoop_abs_MPa=p*(K+1),hub_inner_hoop_MPa=p*J,ideal_friction_Nm=p*2*pi*r*r*L*mu/1000,release=0))
save('press',k)
k=[]
for hot,T,brake,R in product([0,1],[1.65,.60,1.04],[3.5,14],[.7,1.3,2.2,3.5]):
    I=T/(.2421 if hot else .269);Q=1.5*I**2*(.9140945 if hot else .67969)
    for duration in (600,3600,5892):
        temp=40+(Q+brake)*R*(1-exp(-duration/(R*340)))
        k.append(dict(hot=hot,T=T,brake=brake,R=R,I=I,Cu=Q,duration=duration,end_C=temp,limit_R85=45/(Q+brake),release=0))
save('heat',k)
# Compare the actual energized upper to supply limits under head + arm coincidence
k=[]
for stress,coil,Parm in product((0,1),(3.5,14),(0,180,300)):
    yaw=(1.5*(.9140945 if stress else .67969)*(1.65/(.2421 if stress else .269))**2+1.65*pi/6)/(.85 if stress else .87)
    panel=(Parm+2+yaw)/(.82 if stress else .875)
    for rem in (100,160):
        load=panel+coil/.8+rem
        i=2*load/(41.8+(41.8**2-.6*load)**.5)
        k.append(dict(hot=stress,arm=Parm,other=rem,coil=coil,yaw=yaw,P=load,A=i,V=41.8-.15*i,release=0))
save('peaks',k)
