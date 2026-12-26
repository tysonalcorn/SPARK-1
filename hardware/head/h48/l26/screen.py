"""L26 adverse screens. No motor control or physical test."""
from itertools import product,combinations
import math as m,numpy as np,csv
def rows(n):return list(csv.DictReader(open(n+'.csv')))
def save(n,arr):
 with open(n+'.csv','w')as f:
    w=csv.DictWriter(f,list(arr[0])+['release'],lineterminator='\n');w.writeheader()
    for r in arr:w.writerow(r|dict(release=0))
A=[]
for J,rpm,F,delay,scale in product([.09,.09+.000070637*80**2+13.964e-6*81,.75],[3,5],[1.65,4.24,19.77,23.78,25.33],[.008,.027,.060,.15],[1,.8,.6]):
 T=4*9*.9*scale;w=rpm*m.pi/30;alpha=F/J
 lash=(.16+.125*2*m.tan(m.radians(20)))/81
 # Additional unopposed lash after release lag, constant acceleration. Worst loaded flank.
 v=w+alpha*delay;s=w*delay+alpha*delay**2/2+lash
 a=m.sqrt(v*v+2*alpha*lash);b=T-F
 phi=s+a*a*J/(2*b) if b>0 else None
 A.append(dict(J=J,rpm=rpm,drive=F,delay=delay,shaft_factor=scale,T_net=round(b,5),yaw_rpm_at_contact=a*30/m.pi,pinion_rpm=a*270/m.pi,
    post_lash_t=delay+(a-v)/alpha,precontact_deg=m.degrees(s),angle_deg=m.degrees(phi)if phi else 'unbounded',event_J=T*(phi-s)if phi else 'unbounded',
    energy_lim_80=1800*(1-m.exp(-1)),energy_lim_500=1800*(1-m.exp(-80/500)),time_s=delay+(a-v)/alpha+a*J/b if phi else 'unbounded'))
save('stop',A)
A=[]
for mult in (1,1.25,1.5,1.75,2):
 T=4*mult;Ft=T/.009;W=Ft/m.cos(m.radians(20))
 b=971.7-957.5;span=27;R=W*(1+b/span)
 M=W*b;sig=32*M/(m.pi*8**3);tau=16*1000*T/(m.pi*8**3)
 A.append(dict(shock=mult,Ft=Ft,W=W,upper_reaction=R,lower_reaction=R-W,C0_over_R=1370/R,tip_MPa=sig,tau_MPa=tau,mises_MPa=(sig**2+3*tau**2)**.5,
  key_shear8mm_MPa=2*T*1000/8/3/8,contact_ratio=6.37/T,bending_ratio=12.1/T,unkeyed_mm=W*b*b*(span+b)/(3*205000*(m.pi*8**4/64))))
save('shaft',A)
# Four two-sided stops. Solve max work over permitted rigid-plane heights at every surviving station.
A=[]
for missing,gap,stroke,contact,load in product([-1,0,1,2,3],[.35,.60],[.10,.80],[10,23.6],['old','extra']):
 p=np.array([(1,u*71*62/m.hypot(62,116),v*71*116/m.hypot(62,116)) for i,(u,v)in enumerate(product([-1,1],repeat=2))if i!=missing])
 candidates=[]
 for q in combinations(p,3):
    for s in product([-1,1],repeat=3):
        z,ax,ay=np.linalg.solve(np.array(q),np.array(s)*(gap+stroke))
        if max(abs(p@np.array([z,ax,ay])))>gap+stroke+.0001:continue
        ang=m.asin(m.hypot(ax,ay))
        work=(.242*abs(z)+69.32*ang+.28*1.70)if load=='old'else (.310*abs(z)+91*ang+.359*1.70)
        candidates.append((work,z,ang))
 E,z,ang=max(candidates)
 # hypothetical 1.7 radial limit and simultaneous full footprint contact. Both need separate proof.
 F=2*E*1000/stroke
 A.append(dict(reaction=load,lost=missing,gap=gap,stroke=stroke,width=contact,z=z,deg=m.degrees(ang),work_J=E,F_N=F,single_M6_MPa=F/20.1,lid_MPa=6*F*13.5/(contact*10**2),toe_MPa=6*F*6/(contact*9**2),drag_at_point1_Nm=.1*.071*F))
save('impact',A)
A=[]
for rad,ax,tilt,temp in [(0.,0.,0.,0),(.08,.06,.05,15),(.15,.15,.10,40),(.25,.2,.20,60)]:
 err=rad+.125*0+90*12e-6*temp
 g=ax+76*m.tan(m.radians(tilt))+90*23e-6*temp
 A.append(dict(radial=rad,axial=ax,tilt=tilt,temperature_difference=temp,gear_min_approach=.125-err,lip_min=.35-g,lip_max=.35+g,
    upper_tool_tip=966.7-954.35-g,seat_clearance_diam=.020-80*12e-6*temp,pilot_diam=.022-60*12e-6*temp,radial_clear=1.5-rad-46*m.tan(m.radians(tilt))))
save('thermal',A)
A=[]
for amps in [1,1.5,2,2.5,3,4]:
 for rise in [0,40,65]:
    R=1.2*60/304.8*(1+.00393*rise)
    A.append(dict(A=amps,temp_C=20+rise,loop_R=R,drop=R*amps,dissipation=R*amps**2,three_pairs=3*R*amps**2))
save('lead',A)
for i in (0,1,2,3):print(i)
