"""EE45 bounded survey evaluations. Offline only, no device IO."""
from common import *
from itertools import product
from math import sin,radians,hypot,pi,sqrt,exp
import cmath
write('pins',[dict(name=n,sha256=h)for h,n in [p.split()for p in pins.splitlines()]])
a={r['id']:r for r in read('centres')}
old={r['id']:r['group']for r in read('L21-mass')}
rot=[a[q['id']]for q in read('mass')if q['scope']=='vehicle rotating'or old.get(q['id'])in('upper','spinning crown')or q['id'].startswith('split')]
assert len(rot)==610
mx,my=[sum(float(p['g'])*float(p[v]) for p in rot)/1e6 for v in 'xy']
ecc=hypot(mx,my)
assert abs(ecc-.0678808806928611)<1e-7
for r in read('balance-yaw'):
    if r['mode']=='model':
        assert abs(float(r['torque_Nm'])-ecc*(9.80665*sin(radians(float(r['grade_deg'])))+float(r['lateral_m_s2']))-float(r['extra_Nm']))<1e-7
assert not any(min(float(r['spool_radial']),float(r['case_radial']),float(r['mechanical_axial']))>=0 for r in read('brake'))
srcph=[r for r in previous('separate-phases')if r['case']=='guarded'and r['supply' if 'supply'in r else 'profile']=='independent']
prof={r['phase']:r for r in previous('phase')if r['case']=='guarded'}
assert len(srcph)==len(prof)==25
seq=[]
for q in srcph:
    k=q['phase'];s=float(q['seconds'])
    y=s if k in ('moving scan','moving revisit')else float(q['yaw_s'])
    for t,b in ((y,1),(s-y,0)):
        if t:seq.append((k,t,b))
assert sum(t*v for _,t,v in seq)==5892
# L22 electrical hold alternatives. Use phase clustering for upper duration sensitivity.
base=[('level',0,0,.15),('grade',10,.5,.15),('future',10,.5,.15),('request',0,0,1.65)]
temps=[]
for (hold,grade,acc,bias),(env,ta,Rth,kt,scale),tau in product(base,[('plate',25,1.84,.269,1),('thin',40,3,.269*.90,1.1)],[60,300,1200]):
    moment=.2687018 if hold=="future"else ecc
    torque=moment*(9.80665*sin(radians(grade))+acc)+bias
    T=Ta=ta;mx=ta;dwell=0;eng=0;over=0
    for phase,dur,moving in seq:
        I=(1.65 if moving else torque)/kt
        if I>5.4:over+=dur
        # dT/dt = [Ta - T + Rth * P25 * (1 + alpha*(T-25))] / tau.
        p=1.5*I**2*.55*scale
        b=1-.00393*Rth*p
        eq=(Ta+Rth*p*(1-.00393*25))/b
        rise=1-exp(-b*dur/tau)
        avg=eq+(T-eq)*tau*rise/b/dur
        eng+=dur*p*(1+.00393*(avg-25))/3600
        T=T+(eq-T)*rise
        mx=max(mx,T)
        if not moving:dwell+=dur
    temps.append(dict(hold=hold,environment=env,grade=grade,lateral=acc,bias=bias,kgm=moment,hold_Nm=torque,hold_A=torque/kt,
                  moving_A=1.65/kt,dwell_s=dwell,seconds_over5p4=over,tau_s=tau,Rth=Rth,ambient=ta,peak_C=mx,end_C=T,copper_Wh=eng,
                  above85=int(mx>85),above155=int(mx>155)))
write('thermal',temps)
arm=[];required={}
for p in read('final_tasks'):
    k=(p['estimate'],p['task'],float(p['payload']))
    prior=required.setdefault(k,{})
    j=p['joint']
    if j not in prior or float(p['demand'])>float(prior[j]['demand']):prior[j]=p
for (estimate,task,obj),axes in required.items():
    assert len(axes)==3
    for speed in (0,.25):
        motors=[];A=[];flags=[]
        for joint in 'SEW':
            q=axes[joint];t=float(q['demand']);K,r,nom,peak=(.05,1.96,2,3)if q['joint']=='W'else(.096,.33,5,6.7)
            i=t/(101*.52*K)
            w=(t*speed/.52+3*i*i*r*1.30)/.85+6
            motors.append(w);A.append(i)
            flags.append((float(q['over'])>0,i>nom,i>peak))
        arm.append(dict(condition=estimate,task=task,load=obj,speed=speed,arm_kg=q['arm_total'],S_A=A[0],E_A=A[1],W_A=A[2],
               axis_torque_exceeded=sum(f[0]for f in flags),axis_rated_exceeded=sum(f[1]for f in flags),axis_peak_exceeded=sum(f[2]for f in flags),
               supply48_W=sum(motors),grip24_W=12,aggregate_W=sum(motors)+12))
write('arm',arm)
# Literal 48V sample graph points with an explicit very-low-load floor. At <10%, loss at 10% is retained.
curves={'panel':(460.8,[.875,.915,.925,.935,.9375,.94,.94,.94,.938,.9365]),
'legacy':(302.4,[.83,.88,.905,.915,.917,.92,.922,.923,.924,.925]),
'brick':(600,[.80,.87,.88,.90,.91,.913,.916,.919,.92,.92])}
def am_input(w,topology,stress):
    cap,points=curves[topology]
    if stress:return max(w+9,w/.82)
    if w<cap*.10:return w+cap*.10*(1/points[0]-1)
    n=min(10,w*10/cap)
    q=min(9,int(n));eff=points[q-1]+(n-q)*(points[q]-points[q-1])
    return w/eff
def source(P,path,oc=42):
    R,D=path
    i=2*P/(oc-D+sqrt((oc-D)**2-4*R*P))
    return oc*i,oc-D-R*i
schemes=dict(target=(.15,.2),prior=(.35,1))
logs=[];jobs=[]
# Keep the EM energy store for traction alone. N10 only powers the isolated 5 V body domain.
def dispatch(mode,topology,hold,path,method,separate,delay=0,approach="guarded",rec=30):
    kwh=st=mot=ohm=aux=elapsed=0;vmin=v2=99;pk=0
    kt,r,eta=(.269,.67969,.87)if mode=='warm'else(.2421,.9140945,.85)
    torque=next(t['hold_Nm'] for t in temps if t['hold']==hold)
    ub=(.80,.81,.78,10.)if mode=='stress'else(.86,.87,.86,5.)
    for name,sec,yaw in seq+([('settled',111*(30-rec),0)]if rec<30 else []):
        if name=='restart':sec=111*rec
        if name=='settled':name='interroom'
        p=prof[name];duration=sec+(delay*60 if name=='hold'else 0)
        e5,e24,eh,idle=ub
        primary=schemes[path]
        body=float(p['body5']);head=float(p['head5']);control=float(p['safety'])
        grip=12. if name in ('door contact','extra contact','button','door path','door sill','door wait')else 0.
        # Preserve original total 118 W allowance with 12 W on 24 V. Ensure it also covers the 80 mm proxy.
        task='button'if name=='button'else 'pull_down'
        request=max(u['supply48_W']for u in arm if u['task']==task and u['condition']==('planning'if mode=='warm'else 'adverse')and u['speed']==.25)
        armW=float(p['arm48'])
        if grip:
            armW=max(armW-grip,request,168 if mode=='stress'else 0)
        if grip and approach!='guarded':
            task2='button'if name=='button'else ('pull_down'if name in ('door contact','extra contact') else approach)
            armW=max(u['supply48_W']for u in arm if u['task']==task2 and u['condition']=='planning'and u['speed']==(.25 if name!='door wait'else 0))
        if name in ('start','restart'):
            assert armW>0
        if mode=='stress' and not grip:armW=max(armW,30.)
        wind=(1.65 if yaw else torque)/kt
        motor=(1.5*r*wind**2+(1.65*pi/6 if yaw else 0))/eta
        am=armW+motor+2
        a=am_input(am,topology,mode=='stress')
        bus5=body/e5
        bus24=(control+grip+head/eh)/e24
        n40=a+bus24+idle+(0 if separate else bus5)
        n10=(bus5+1 if separate else 0)
        x,v=source(n40,primary)
        y,vv=source(n10,primary)
        dt=duration/3600
        kwh+=x*dt;aux+=y*dt;mot+=motor*dt;ohm+=(x+y-n40-n10)*dt;elapsed+=dt
        vmin=min(vmin,v);v2=min(v2,vv);pk=max(pk,x/42)
        if method:logs.append(dict(profile=mode,variant=topology,hold=hold,path=path,separate=separate,phase=name,yaw=yaw,sec=duration,
             yaw_A=wind,yaw_W=motor,grip24_W=grip,arm_W=armW,total_AM_W=am,AM_in=a,B5_in=bus5,HC_in=bus24,N40_Wh=x*dt,N10_Wh=y*dt,volts=v))
    # Prior EE44 adverse traction plus delay, never credited to upper loads.
    baseWh=643.0005388+42*delay/60
    return dict(profile=mode,variant=topology,hold=hold,path=path,separate=separate,delay_min=delay,door=approach,burst_s=rec,hours=elapsed,motor_Wh=mot,
            resistive_and_D_Wh=ohm,N40_Wh=kwh,N40_margin=1152-kwh,N40_65_margin=998.4-kwh,N10_Wh=aux,N10_margin=288*separate-aux,
            min_V=vmin,N10_min_V=v2 if separate else '',peak_A=pk,traction_Wh=baseWh,traction_margin=790.272-baseWh,
            new_upper_Wh_if_single=kwh/.6,ideal_N40_charge_h=kwh/546)
for mode,top,h,path,separate in product(['warm','stress'],curves,[v[0]for v in base],schemes,[0,1]):
    jobs.append(dispatch(mode,top,h,path,top=='panel'and path=='target',separate))
write('mission',jobs);write('phase',logs)
extra=[dispatch('warm','panel',h,'target',False,separate,30)for h in ('grade','future','request')for separate in [0,1]]
write('delay',extra)
# Limit simultaneous draws separately. No load shedding credited. Add momentary arm with a separate gripper.
fault=[]
for top,mode,arm_w,separate,path in product(curves,['warm','stress'],[118,180,240,300],[0,1],schemes):
    mv=45.0836531 if mode=='warm'else 75.9439833
    am=arm_w+2+mv
    h=(53.78/.78+49+12)
    p=am_input(am,top,True)+h/.81+10+(0 if separate else 54/.8)
    raw,v=source(p,schemes[path])
    den=schemes[path][0]
    lim={'legacy':296.352,'panel':456.192,'brick':588}[top]
    fault.append(dict(topology=top,mode=mode,path=path,arm_W=arm_w,split=separate,AM_W=am,margin48=lim-am,load24_W=h,margin24=148.176-h,
            P_W=p,input_A=raw/42,terminal_V=v,margin_V=v-40,required_OCV=40+schemes[path][1]+den*p/40,
            maximum_R_at42=(42-40-schemes[path][1])*40/p,loss_W=raw-p))
write('peak',fault)

turns=[]
for h,contact,rec in product(['grade','future'],['guarded','bar','pull','pull_down'],[10,20,25,30]):
    d=dispatch('warm','panel',h,'target',False,0,approach=contact,rec=rec)
    turns.append(d)
write('duration',turns)
# Timing check. Compare L22 static solution and the hot appliance screen for every case.
checks=[]
for r in read('balance-yaw'):
    if r['mode'] not in ('model','future_38kg70mm') or r['grade_deg']!='10'or float(r['lateral_m_s2'])!=.5 or float(r['extra_Nm'])!=.15:continue
    hold='grade'if r['mode']=='model'else 'future'
    t=next(x for x in temps if x['hold']==hold and x['environment']=='plate')
    assert abs(t['hold_A']-float(r['A']))<1e-6
    checks.append(dict(hold=hold,Arms=t['hold_A'],L22_dc_W=r['drive_W'],angular_energy_excess_vs_EE44_A=t['hold_A']-2.3270961))
write('standing',checks)

# Independent budget thresholds. Do not reduce capture time, number of views or dwell duration.
budget=[];fallback=[]
for mode,h in product(['warm','stress'],['grade','future']):
    group=[r for r in logs if r['profile']==mode and r['hold']==h and not r['separate']]
    assert abs(sum(r['sec']for r in group)-28162.71352)<.0001
    energy=sum(r['N40_Wh']for r in group)
    def rate(phase):return sum(r['N40_Wh']for r in group if r['phase']==phase)/sum(r['sec']for r in group if r['phase']==phase)
    ideal=energy-rate('authorized export')*2885.86152
    limit=30-(energy-1152)/(111*(rate('restart')-rate('interroom')))
    # Sensitivity only. A two minute post-survey positioning challenge, no credit for physical connector motion.
    cable=2*rate('door contact')*60
    budget.append(dict(mode=mode,hold=h,Wh=energy,watts_to_save=(energy-1152)/7.82297598,
                 required_usable=energy/(1920*.8),burst_s_for_zero=limit,ideal_external_export_margin=1152-ideal,
                 additional_120s_Wh=cable,positioning_margin=1152-energy-cable))
    for rooms in [8,12,18,20,21,22,23,24]:
        total=0;elapsed=0
        for r in group:
            tag=r['phase'];n=rooms;rev=math.ceil(n/4)
            factor=1
            if tag in ['interroom','moving scan','quality check']:factor=n/24
            if tag in ['door contact','door path','door sill','pivot']:factor=(n+rev)/30
            if tag=='door wait':factor=(10*(n+rev)+120)/420
            if tag=='moving revisit':factor=rev/6
            if tag=='restart':factor=(3*(n+rev)+21)/111
            if tag=='authorized export':factor=(n*210+rev*180)/6120
            total+=factor*r['N40_Wh']
            elapsed+=r['sec']*factor
        k=math.ceil(24/rooms)
        fallback.append(dict(mode=mode,hold=h,rooms=n,visits=n+rev,leg_min=elapsed/60,leg_Wh=total,leg_margin=1152-total,
                        charge_minimum_h=total/546,starts=k,ideal_min_if_equal_legs=(k*elapsed/60 if n*k==24 else '')))
write('conditions',budget);write('outings',fallback)
