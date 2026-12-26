# SPDX-License-Identifier: MIT
"""Screens only. SI derived explicitly from mm inputs. Sources and limitations in review.md."""
from common import *
from collections import defaultdict
from math import sqrt,pi
G=9.80665
def vehicle():
    add=read((home/'input/adders.csv').read_bytes())
    m0=sum(float(i['kg'])for i in add)
    print('appearance add',m0)
    station=sum(float(i['kg'])for i in data('support_mass'))
    assert station<5.3
    log=[];contact=[];fault=[];cross=[]
    for r in ee('G44-handoff'):
        wh=float(r['wheel_kg']);m=float(r['EE45_kg']);base=float(r['bay_kg'])
        x,y,z=[(float(r[k])*m+sum(float(i['kg'])*float(i[k])for i in add)+(-5*4*wh if k=='x'else 0))/(m+m0) for k in 'xyz']
        m+=m0
        log.append(dict(pose=r['pose'],wheel=wh,bay=base,EE45kg=r['EE45_kg'],added=m0,total=m,X=x,Y=y,Z=z,floor_unassigned=5.3-station,unassigned_inside_bay_after_N20=base-5.3,unassigned_inside_bay_after_N40=base-11.1,residual110=110-m))
        if wh!=5 or base!=20:continue
        for grade,fx,ax,ay in product([0,.01],[0,22.2],[-1,1],[-1,1]):
            # Quasi-static resultant, force and slope both toward longitudinal edge.
            u=(x+13+ax*(grade*z+fx*1016/(m*G)))/189
            v=y/236
            # Support triangle if one wheel unloads; excludes lost corner when ax*u+ay*v >0.
            a=(1+ax*u)*(1+ay*v)/4
            contact.append(dict(pose=r['pose'],grade=grade,force=fx,sx=ax,sy=ay,U=u,V=v,bilinear_N=a*m*G,lost_corner_inside=int(ax*u+ay*v<=0),signed_support_mm=-(ax*u+ay*v)/hypot(1/189,1/236)))
            if fx or grade or r['pose']!='park':continue
            n=m*G*a
            for h in [3,6.35]:
                rr=.0675;p=sqrt(2*rr*h/1000-(h/1000)**2)
                for q in [1,1.5]:
                    wheel=n*q
                    # Concentrated drag counted once per comparison. No automatic equalization.
                    tau=1.5*(wheel*p+.055*rr*m*G/4)
                    cross.append(dict(sx=ax,sy=ay,lip=h,factor=q,N=wheel,requested=tau,margin23_6=23.6-tau,mu_force_equivalent=tau/(wheel*rr),rpm=.06*60/(2*pi*rr)))
        if r['pose']!='park':continue
        for speed,mu,lag,k,side in product([.03,.06],[.35,.6],[.02,.08,.16,.25],[.18,.32],[-1,1]):
            # Selected side tires saturate together at t=0. Torque about CG; continuing other drive is prohibited.
            w=.236;L=(1+side*y/236)/2
            a=mu*G*L;b=mu*G
            dt=min(lag,speed/a)
            v1=max(0,speed-a*dt)
            t=a*dt*abs(w*side-y/1000)/k**2
            d=speed*dt-a*dt**2/2+v1*v1/(2*b)
            th=t*(dt/2+v1/b)
            fault.append(dict(v=speed,mu=mu,lag=lag,k=k,side=side,L=L,translation_mm=d*1e3,yaw_lower_model_deg=degrees(th),residual_yaw_deg_s=degrees(t),corner_travel_at450_mm=th*450,nom_reaction_pct=100*L))
    save('balance',log);save('contact',contact);save('split',fault);save('lip',cross)
    z=next(q['Z']for q in log if q['pose']=='park'and q['wheel']==5 and q['bay']==20)
    x=next(q['X']for q in log if q['pose']=='park'and q['wheel']==5 and q['bay']==20)
    rows=[]
    for mass,grade,v,mu,growth in product([100,110],[0,.01],[.03,.06],[.35,.6],[0,50]):
        d=(176-x-growth)/1000;h=(z+growth)/1000
        rows.append(dict(m=mass,grade=grade,speed=v,mu=mu,CG_adverse=growth,static_spare_mm=1000*(d-h*(mu+grade)),potential_J=mass*G*(hypot(h,d)-h-grade*d),translation_x2_5_J=1.25*mass*v*v,park_uniform_Nm=1.5*mass*G*grade*.0675/4,front_shift_N=mass*G*h*(mu+grade)/.378))
    save('tip',rows)
def mount():
    # Eccentric outer contact lifts one edge of a single-row mount; idealized two fasteners.
    vals=[]
    for wt,active,preload,pry,foot in product([110*G*.25,110*G*.45,110*G*.70],[1,2],[0,5],[1,1.5],[7,10]):
        F=1.5*wt;lever=118;root=F*(lever-foot)
        sep=pry*root/(foot*active)
        bolt=sep+1000*preload
        sigma=bolt/20.1;t=.6*F/active/20.1
        vals.append(dict(kg_contact=wt/G,active=active,pre_kN=preload,pry=pry,toe=foot,external_N=sep,direct_plus_N=bolt,vm_MPa=sqrt(sigma*sigma+3*t*t),conditional580=int(hypot(sigma,sqrt(3)*t)<580),
                  direct_pull_thread_MPa=bolt/(.5*pi*5.35*10),land_bend_MPa=6*root/(active*26*18**2),pilot_bearing_MPa=.6*F/(10.3*3*active),rail_torsion_Nm=root/1000,
                  rail_twist_deg=degrees(root*108/(26000*.1406*20**4))))
    save('joint',vals)
def power():
    budget=[];routes=[]
    for h,W in product([3,4,float(ee('duration')[0]['hours'])],[65,82.194,115,145]):
        for brake,frac in product([0,10,20],[.25,.55]):
            net=W+4*brake*frac/.9
            budget.append(dict(hours=h,other_dc_W=W,coil_W=brake,release_fraction=frac,N20_alloc_Wh=576,total_Wh=net*h,margin=576-net*h,unallocated_W=576/h-4*brake*frac/.9,rated_input_sufficient=int(net/36.4<10)))
    save('traction',budget)
    full=ee('duration')
    for r in full:
        h=float(r['hours']);wh=float(r['N40_Wh'])
        if r['separate']!='0':continue
        for dur in [3,4,h]:
            need=wh*dur/h
            routes.append(dict(mode=r['profile'],hold=r['hold'],door=r['door'],burst_s=r['burst_s'],hours=dur,averageW=wh/h,upper_Wh=need,N40_margin=1152-need,N40_adverse=998.4-need,N20_margin_at82W=576-82*dur,scaled=int(dur!=h)))
    save('payload',routes)
    plans=[]
    for r in ee('outings'):
        n=int(r['rooms'])
        if n not in (8,12):continue
        t=float(r['leg_min'])/60;w=float(r['leg_Wh'])
        for wh in [82,115,145]:
            a=w/546;d=t*wh
            plans.append(dict(mode=r['mode'],hold=r['hold'],rooms=n,h=t,legs=24//n,N40_Wh=w,N40_margin=1152-w,traction_dc_W=wh,N20_Wh=d,N20_margin=576-d,upper_ideal_min_h=a,if_5A_N20_h=d/273,parallel_min_total_h=t*24/n+(24//n-1)*max(a,d/273)))
    save('recovery',plans)
def joints_limit():
    q=[];ar=[];rates=[]
    for r in g('task_peak'):
        if r['estimate']!='adverse':continue
        tag=r['joint'];task=r['task'];obj=float(r['kg'])
        nominal=2 if tag=='W'else 5
        k=.05 if tag=='W' else .096
        # 15g or 10g extra design allowance at farthest fingertip. Counted in addition to G44.
        m=.015 if task=='tray' else .010 if task.startswith('dock')else 0
        extra=1.5*(G+.30)*m*dict(S=.814,E=.499,W=.194)[tag]
        tau=float(r['max_Nm'])+extra
        alpha=tau/(101*.52*k)
        ref=float(r['ref'])
        q.append(dict(task=task,payload=obj,joint=tag,prior=r['max_Nm'],added=extra,request=tau,station_force=r['peak_F'],offset75=r['offset75_Nm'],rated=ref,at_rated=ref-tau,A=alpha,nominal=nominal,max_duty_at_idle0=min(1,(nominal/alpha)**2),I2R3_at1_30=3*alpha*alpha*(1.96 if tag=='W'else .33)*1.30,required_eta=tau/101/k/nominal))
        if tag!='W':
            for rate,T in [(0,0),(.25,0),(2000/101*2*pi/60,30),(34*2*pi/60,15)]:
                rates.append(dict(task=task,kg=obj,joint=tag,rad_s=rate,output_rpm=60*rate/(2*pi),shaft_W=rate*tau,supplied_Nm=T or 'TBD',margin=T-tau if T else 'TBD'))
        # Constant initial-gravity torque sensitivity, unloaded initiation + later capture.
        if tag!='S':continue
        gtorque=float(r['arrest'])/9+extra/1.5
        for j,delay,v in product([.35,.85,1.6],[.02,.066,.108],[0,.25]):
            angle=v*delay+.5*gtorque*delay**2/j
            v2=v+gtorque*delay/j
            energy=.5*j*v2*v2
            req=1.5*(gtorque+energy/radians(1))
            ar.append(dict(task=task,kg=obj,J=j,delay_s=delay,initial=v,G=gtorque,drop_deg=degrees(angle),hit_omega=v2,kinetic_J=energy,factored_1deg=req,arrest5plus1=9*gtorque,hot60_ideal_margin=54-req,hot100_ideal_margin=90-req))
    save('actuation',q);save('rate',rates);save('arrest',ar)
if __name__=='__main__':
    vehicle();mount();power();joints_limit()
