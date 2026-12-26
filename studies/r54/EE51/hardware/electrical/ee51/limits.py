"""Independent storage. Protective limits and fault arithmetic, never controller firmware."""
from base import *
from itertools import product
margin=[];therm=[]
# Compare electrical load envelope on the low-voltage boundary, before supplement. Actual simultaneous rail losses.
for arch in ['shared','split']:
 one=arch=='shared'
 for cond in ('typ','hot','hotter'):
    d_eff=({'typ':.93,'hot':.88,'hotter':.82}if one else{'typ':.9,'hot':.82,'hotter':.82})[cond]
    a_eff=.92 if cond=='typ'else .82;te=.90 if cond=='typ'else .82
    for T,V in product([25,40,50,60],[40.,40.5,44.,48.,54.6]):
        for scope,loads,loss in [
          ('sill-D',[193.88282616/d_eff+86/te,(364.11764706-193.88282616)/d_eff+86/te],364.11764706*(1/d_eff-1)+172*(1/te-1)),
          ('offset-D',[193.88282616/d_eff+106/te,(395-193.88282616)/d_eff+66/te],395*(1/d_eff-1)+172*(1/te-1)),
          ('axle-D',[230/d_eff+86/te,134.11764706/d_eff+86/te],364.11764706*(1/d_eff-1)+172*(1/te-1)),
          ('yaw95-U',[242/a_eff+67.5+13+.015*V,95/te+12.4/.8+129.94871795/.81],242*(1/a_eff-1)+95*(1/te-1)+3.1+129.94871795*(1/.81-1)+13.5),
          ('full-U',[242/a_eff+67.5+13+.015*V,196.8/te+12.4/.8+129.94871795/.81],242*(1/a_eff-1)+196.8*(1/te-1)+3.1+129.94871795*(1/.81-1)+13.5),
          ('yawfault-U',[242/a_eff+67.5+13+.015*V,240/te+12.4/.8+129.94871795/.81],242*(1/a_eff-1)+240*(1/te-1)+3.1+129.94871795*(1/.81-1)+13.5)]:
            p=sum(loads)
            if one:
                r=.00625
                a=2*p/(V+math.sqrt(V*V-4*p*r));b=0.;drop=a*r
                loss_br=drop*a;solo=group=20.
            else:
                a,b=(w/(V-.15)for w in loads);drop=.15;loss_br=(a+b)*drop
                solo={25:16,40:12.8,50:11.3,60:9.1}[T]
                group={25:11.4,40:9.6,50:8.3,60:6.2}[T]
            margin.append(dict(arch=arch,env=cond,C=T,V=V,case=scope,A1=a,A2=b,total=a+b,margin_to_22A5=22.5-a-b,
                 solo_margin=solo-max(a,b),adjacent_margin=group-max(a,b),branch_W=loss_br,module_heat_W=loss,
                 post_V=V-drop,bus40_margin=V-drop-40,wire_W_at35mOhm=(a+b)**2*.035,case_rated_output=int(scope!='yawfault-U'and(one or scope!='axle-D'))))
    for group,w,eff,rating,natural in [('yaw',196.8,te,216,.73),('aux',172,te,216,.73),('arm',242,a_eff,302.4,1),('drive',395 if one else 201.11717,d_eff,460.8 if one else 216,1 if one else .73)]:
        q=w*(1/eff-1)
        is_tep=group in ('aux','yaw')or(group=='drive'and not one)
        therm.append(dict(arch=arch,load=group,condition=cond,out_W=w,eff=eff,heat=q,plate_margin=rating-w,unassisted_73pct_sensitivity_margin=natural*rating-w,
                         needed_max_K_W_at40=75/q if is_tep else '',rise_if_6K1=q*6.1 if is_tep else ''))
write('protection',margin);write('thermal',therm)
v=[]
for family,nom,tol,ripple,rail_lo,rail_hi,eta in [('D_RSD',26,.025,.12,24,48,.88),('D_TEP',26,.012,.24,24,48,.82),('yaw_TEP',48,.012,.48,44,52.8,.82)]:
 for trim,cable,temp in product([0,.01],[.25,.6,1.],[0,30]):
    er=tol+trim+.0004*temp
    lo=nom*(1-er)-ripple/2-cable;hi=nom*(1+er)+ripple/2
    v.append(dict(rail=family,trim=trim,cable=cable,dT=temp,low=lo,high=hi,margin_under=lo-rail_lo,margin_over=rail_hi-hi,full_A=(395 if family=='D_RSD'else 201.11717 if family=='D_TEP' else 196.8)/lo))
write('regulated',v)
fault=[]
for rail,C,V0,limit in [('Dshared',3700,30,48),('Dsplit',3700,30,48),('yaw',930,50,52.8)]:
 for p,pulse in product([95,196.8,395,800],[.05,.5,1,5]):
    E=C*1e-6*(limit**2-V0**2)/2
    fault.append(dict(rail=rail,cap_uF=C,vstart=V0,critical_V=limit,W=p,pulse_s=pulse,J=p*pulse,headroom_J=E,elapsed_ms=1000*E/p,
             internal_4R7_atstart=V0**2/4.7,margin_atstart=V0**2/4.7-p,max_temperature40_20W_duty=min(1,20/p)))
write('regen',fault)
r=[]
for C,ohm in product([930,3700,5000,10000],[10,22,47]):
 f=C*1e-6;v=54.6
 r.append(dict(C_uF=C,R=ohm,Ipeak=v/ohm,Pinitial=v*v/ohm,step_E=.5*f*v*v,
     t_to_0p2V_s=f*ohm*math.log(v/.2),closer_A_at_8mOhm=.2/.008,closer_A_at_35mOhm=.2/.035,
     discharge_1k_to5_s=f*1000*math.log(v/5),discharge_1k_W=v*v/1000,stuck_dissipation_W=v*v/ohm))
write('inrush',r)
# Comparative capacity, current and cost against a larger uninterrupted architecture. No DIY modules.
e=[]
for row in read(O/'profile.csv'):
 if row['env']!='service' or row['route']!='survey' or row['n']!='1':continue
 for volt in [40,45,48]:
    u,d=(float(row[c+'_Wh'])for c in 'UD')
    au,ad=u/volt/.52,d/volt/.52
    e.append(dict(case=row['case'],mode=row['mode'],terminal_V=volt,upper_min_Ah=au,drive_min_Ah=ad,illustrative_nameplate_Wh=48*(au+ad),linear_pack_total_kg=(au+ad)/5,
                  delta_vs_pair=(au+ad)/5-12,bare_pack_cost_linear_only=(au+ad)/30*649.99))
write('uninterrupted',e)
levers=[]
for route,n in [('mixed3',1),('mixed4',1),('survey',1)]:
 totals={}
 for item in read(O/'components.csv'):
    if item['mode']=='stress'and item['case']=='shared'and item['route']==route and int(item['n'])==n:
        totals[item['subsystem']]=float(item['Wh'])
 seq=[k for k in rows('stages')if k['route']==route and k['mode']=='stress'and k['n']=='1']
 parked=sum(float(r['s'])/3600 for r in seq if r['stage']in ('review','hold','isolate'))
 capture=sum(float(r['s'])/3600 for r in seq if r['stage']in ('moving scan','moving revisit'))
 duration=sum(float(r['s'])/3600 for r in seq)
 for name,impact,domain in [
    ('Pi5 parked to 3.1 W board only',parked*(5-3.1),'U'),('Pi5 idle throughout lower bound',totals['Pi5 CPU']-duration*3.1,'U'),
    ('SSD 4 W to 1.5 while capture - throughput hold',capture*2.5,'U'),('keep all safety 24 V',0,'U'),
    ('one additional 10 W continuous',-duration*10,'either'),('24 arm restarts x 2s 300W',-4,'U'),('100 extra 2s 300W wake events',-100*2*300/3600,'U'),
    ('remove 50 W brake output at same duty',totals['brake coils']*50/80/.82,'D')]:
    levers.append(dict(route=route,source=domain,comparison=name,Wh_gain=impact,h=duration))
write('levers',levers)
