"""Offline design sensitivities, no device control."""
from base import *
from itertools import product
from collections import defaultdict
sqrt=math.sqrt
# Sparse visual readings of supplier constant-current reports, Figure 2 only. Ah and V. No extrapolation.
chart={'U':[(0,53),(1,51.6),(5,50.5),(10,48.35),(15,46.4),(18,45.1),(20,44.4),(25,42.3),(27,40.6),(29.281,37.)],
       'D':[(0,57),(1,55.5),(5,54.2),(10,51.9),(15,49.8),(18,48.45),(20,47.65),(25,45.35),(27,43.5),(28.584,39.18)]}
def curve(k,q):
 if q<0 or q>chart[k][-1][0]:return None
 for (x,y),(x2,y2)in zip(chart[k],chart[k][1:]):
    if x<=q<=x2:return y+(y2-y)*(q-x)/(x2-x)
def point(W,v,r):
 if v==None or v*v<4*W*r:return 0.,0.
 i=2*W/(v+sqrt(v*v-4*W*r));return i,v-i*r
def screen(k,q,p,health=.85,sag=.75,res=.035):
 v=curve(k,q/health)
 return point(p,v-sag-.2,res)if v else (0.,0.)
# Reconstruct inherited stage order. Chronological travel is ahead of handoff.
jobs=defaultdict(list)
for t in rows('stages'):jobs[t['mode'],t['route'],int(t['n']),int(t['j'])].append(t)
for m in ['warm','stress']:
 for n in [3,6]:
    for j in range(1,n+1):
        seq=jobs[m,'late',n,j]
        term=['review','authorized export','isolate']
        jobs[m,'late',n,j]=[r for r in seq if r['stage']not in term]+[r for r in seq if r['stage']in term]
 for j in range(1,4):
    jobs[m,'desk',4,j]=[t for t in jobs[m,'late',3,j]if t['stage']not in ['review','authorized export']]
 jobs[m,'desk',4,4]=[q for name in ['start','review','authorized export','isolate']for q in jobs[m,'late',3,3]if q['stage']==name]
def am(p,mode):
 if mode=='stress':return max(p+9,p/.82)
 curve=[.875,.915,.925,.935,.9375,.94,.94,.94,.938,.9365]
 if p<46.08:return p+46.08*(1/.875-1)
 a=min(10,p/46.08);b=min(9,int(a));return p/(curve[b-1]+(a-b)*(curve[b]-curve[b-1]))


aMap={(r['profile'],r['phase'],int(r['yaw'])):float(r['arm_W'])for r in rows('ephase')}
def upper(t,m,y):
 on=float(t['yaw_W'])>0
 if y=='prior':return float(t['U_W'])+10
 arm=aMap[m,t['stage'],int(on)]
 base=float(t['U_W'])+10-am(arm+2+float(t['yaw_W']),m)-float(t['coil_W'])/.8+am(arm+2,m)
 rest,watt= (6,50) if y=='split50'else(10,95)
 # Reproduce L26 brake with motion. Include 9 W new converter no-load penalty as a floor.
 raw=watt if on else rest
 return base+max(raw+9,raw/(.9 if m=='warm'else .82))+12.4*on/.8
D={(t['mode'],t['event'],float(t['Rph'])):float(t['W']) for t in rows('eduty') if t['split']=='rigid'}

# Source measurements are absent. Preserve schematic allowances and differential stress levers.
loads=rows('loads')
Daux={(t['mode'],t['event']):float(t['aux']) for t in rows('eduty')if t['split']=='rigid' and float(t['Rph'])==.24}
def split(t,m,case):
 stage=t['stage']; on=int(float(t['yaw_W'])>0);stress=m=='stress';single=case!='pair'
 p=aMap[m,stage,on]
 cat='scan'if stage in ['moving revisit','moving scan']else 'export'if stage=='authorized export'else 'park'if stage in ['hold','review','isolate']else 'travel'
 u={a['item']:float(a[cat+'_W'])for a in loads}
 u['grip']=12.*(stage in ['door contact','door wait','door path','door sill','extra contact','button'])
 u['arm work']=p if p>30 else 0
 u['arm idle']=p if p<=30 else 0
 u['arm control']=2
 u['arm loss']=am(p+2,m)-p-2
 u['yaw motion']=95.*on
 u['yaw standby']=10.*(1-on)
 u['yaw brake']=12.4*on
 u['yaw loss']=max(9,(u['yaw motion']+u['yaw standby'])*(1/(.82 if stress else .90)-1))+3.1*on
 u['extra reserve']=10.
 u['LV conversion and unassigned']=upper(t,m,'split95')-sum(u.values())
 old=D[m,stage,.24]if 'sill' not in stage else 524.11764706
 move=Daux[m,stage]>0;coil=(80 if stress else 56)if move else 0
 control=(60 if stress else 38)if move else old
 d={'control and safety':control,'control conversion':0.,'brake coils':coil,'brake conversion':coil*(1/.85-1),'extra reserve':12.}
 traction=max(0,old-control-coil/.85)
 d['motion envelope']=traction
 d['supply loss']=max(3.,max(0,old-160)*(1/.88-1))
 d['branch breaker']=0;u['branch breaker']=0
 if case!='EE50':
    # Update single / pair conversion on all active watts. D aux 24 regulates logic & brake, including small stationary loads.
    auxeff=.82 if stress else .90
    e=(.88 if single else .82)if stress else (.93 if single else .90)
    d['supply loss']=max(9 if single else 6,traction*(1/e-1))
    if case in ('capture','lean','brake','trim') and p<=30:
        # Requires redundant independent stow detect, positive rest & isolated arm converter.
        u['arm idle']=0;u['arm loss']=0
        u['arm control']=4
    if case in ('lean','brake','trim'):
        if not on:
            u['yaw standby']=4;u['yaw loss']=0
        # Keep every sensor, compute module, fan, head exposure, arm work, brake, supervisor. Dim non-status trim only.
        u['iris RGB']=min(.75,u['iris RGB']);u['mast ring']=.36
    if case in ('brake','trim')and move:
        # Only the separately screened geared motor has 7.5 W electromagnetic brake. No transfer to G49.
        d['brake coils']=30
    if case=='trim'and not move:
        # Stationary, mechanical restraint confirmed. No change to D safety or sensor loads.
        d['supply loss']=2
    d['control conversion']=control*(1/auxeff-1)
    d['brake conversion']=d['brake coils']*(1/auxeff-1)
    for a in [u,d]:
        I=sum(a.values())/40
        a['branch breaker']=I*I*.00625 if single else .15*I
 return u,d
profiles=['EE50','shared','pair','capture','lean','brake','trim']
paths=[('mixed3',1),('mixed4',1),('survey',1),('survey',3),('late',3),('desk',4)]
res=[];summary=[];audit=[];components=[];phase=[];completed={}
oldlegs={(t['env'],t['mode'],t['route'],int(t['n']),int(t['j'])):t for t in rows('oldlegs')if t['model']=='SWT_reg'}
for case in profiles:
 for (m,route,n,j),seq in jobs.items():
    if (route,n)not in paths:continue
    profile=dict(case=case,mode=m,route=route,n=n,j=j)
    wh=[defaultdict(float),defaultdict(float)];segments=[];duration=0
    for t in seq:
        uu,dd=split(t,m,case)
        if route=='desk' and j==4:dd={k:0 for k in dd}
        hours=float(t['s'])/3600;duration+=hours
        for c,a in enumerate([uu,dd]):
            for k,v in a.items():wh[c][k]+=v*hours
        wu,wd=sum(uu.values()),sum(dd.values())
        segments.append((hours,wu,wd))
        if route in ['mixed3','mixed4']or (route=='survey'and n==1):
            phase.append(profile|dict(stage=t['stage'],s=3600*hours,on=int(float(t['yaw_W'])>0),U=wu,D=wd,U_Wh=wu*hours,D_Wh=wd*hours))
    for c,tot in enumerate(wh):
        for k,v in tot.items():components.append(profile|dict(domain='UD'[c],subsystem=k,Wh=v,avg_W=v/duration))
    for env,health,r,sag in [('service',.85,.035,.75),('cold',.75,.06,2)]:
        ah=[0.,0.];minutes=0;mn=[100.,100.];peak=[0.,0.];valid=True;gate=''
        for hours,wu,wd in segments:
            N=math.ceil(hours*60)
            for _ in range(N):
                vs=[screen('U',a,w,health,sag,r)for a,w in zip(ah,(wu,wd))]
                if min(v for i,v in vs)<39.2 or max(i for i,v in vs)>30:
                    valid=False;break
                for i,(cur,v)in enumerate(vs):
                    if not gate and (v<40.15 or cur>22.5):gate='rail at %.1f'%minutes
                    mn[i]=min(mn[i],v);peak[i]=max(peak[i],cur)
                    ah[i]+=hours*cur/N
                    if not gate and ah[i]>15.6:gate='reserve at %.1f'%minutes
                minutes+=hours*60/N
            if not valid:break
        wu,wd=map(lambda a:sum(a.values()),wh)
        ev=profile|dict(env=env,plan_min=duration*60,modeled_min=minutes,full_curve=int(valid),U_Wh=wu,D_Wh=wd,UA=ah[0],DA=ah[1],Umin=mn[0],Dmin=mn[1],Umax=peak[0],Dmax=peak[1],first_screen=gate or ('curve' if not valid else ''),margin=15.6-max(ah)if valid else '',pass_energy=int(valid and not gate),U_nameplate_at40_Ah=wu/(.52*40),D_nameplate_at40_Ah=wd/(.52*40))
        for i,c in enumerate('UD'):
            # Reserve recheck at enlarged depth on new adverse simultaneous 40 V boundary.
            watts=(242/.82+196.8/.82+12.4/.8+129.94871795/.81+67.5+13+.9 if i==0 else 172/.82+395/.82) if sum(wh[i].values())else 0
            ia,va=screen('U',ah[i]*1.25,watts,health,sag,r)
            ev[c+'_burstA']=ia if valid and va else ''
            ev[c+'_burstV']=va if valid and va else ''
            ev[c+'_burst_ok']=int(valid and va>=40.15 and ia<=22.5)
        res.append(ev)
        if case=='EE50':
            ref=oldlegs[env,m,route,n,j]
            audit.append(profile|dict(env=env,dU=ah[0]-float(ref['UA']),dD=ah[1]-float(ref['DA']),dt=minutes-float(ref['time'])))
        completed[case,m,env,route,n,j]=ev
for (case,m,env,(route,n)) in product(profiles,['warm','stress'],['service','cold'],paths):
    legs=[completed[case,m,env,route,n,j]for j in range(1,n+1)]
    summary.append(dict(case=case,mode=m,env=env,route=route,n=n,plan_min=sum(e['plan_min']for e in legs),U_Wh=sum(e['U_Wh']for e in legs),D_Wh=sum(e['D_Wh']for e in legs),complete=sum(e['full_curve']for e in legs),passed=sum(e['pass_energy']for e in legs),peak_ok=sum(e['U_burst_ok']*e['D_burst_ok']for e in legs),worstUA=max(e['UA']for e in legs),worstDA=max(e['DA']for e in legs)))
for k,v in [('energy',res),('profile',summary),('replay',audit),('components',components),('phases',phase)]:write(k,v)
print('replay',max(max(abs(v[t])for t in ('dU','dD','dt')) for v in audit))
timeline=[];brief=[]
def simulate(seq,model,count,gate,rate,service,taper):
 t=0.;admit={};free={'U':0,'D':0};wait=0
 for j,(minutes,ua,da) in enumerate(seq):
    k=j%count
    meet=max(admit.get((k,c),0)for c in 'UD')
    key=dict(model=model,sets=count,per_island=1,gate=gate,effective_A=rate,pause_min=service,taper_min=taper)
    if j:
        gap=max(0,meet-t-(service if gate=='departure'else 0))
        wait+=gap;t+=gap+service
    begin=t;t+=minutes
    for c,ah in [('U',ua),('D',da)]:
        request=t+service
        needed=j+count<len(seq)and(c=='U'or seq[j+count][2]>0)
        # Do not assign a charger until a pack is out of service. Reserve one slot per island.
        start=max(request,free[c]);done=start+ah*60/rate+taper
        if needed:admit[k,c]=free[c]=done
        timeline.append(key|dict(leg=j+1,island=c,kit=k+1,start=begin,off_at=t,Ah=ah,need_later=int(needed),earliest=request if needed else '',
             charging=start if needed else '',recharged=done if needed else '',queue=start-request if needed else ''))
 brief.append(key|dict(powered=sum(q[0]for q in seq),parked=service*(len(seq)-1),wait=wait,elapsed=t,largest=max(max(u,d) for m,u,d in seq),within156=int(max(max(u,d)for m,u,d in seq)<=15.6)))


for case in profiles:
 for route,n in [('desk',4),('late',3),('survey',3)]:
    for env in ['service','cold']:
        legs=[completed[case,'stress',env,route,n,j]for j in range(1,n+1)]
        if any(not e['pass_energy']for e in legs):continue
        seq=[(e['plan_min'],e['UA'],e['DA'])for e in legs]
        for kits in [1,2,3]:
            for rate,service,taper in [(3.75,30,30),(3,45,60)]:
                simulate(seq,'/'.join([case,route,env]),kits,'before_service',rate,service,taper)
write('logistics',brief);write('queue',timeline)

# Numerical design targets. Preserve every timing interval and safety state, vary only the individual moving brake demand.
targets=[]
for route,n,env,mode,quiescent,spare in product(['mixed3','mixed4'],[1],['service','cold'],['stress'],[9,2],[0,5,10]):
 health,r,sag=(.85,.035,.75)if env=='service'else(.75,.06,2)
 seq=jobs[mode,route,n,1]
 def check_coil(w):
    ah=0
    for t in seq:
        hrs=float(t['s'])/3600;d=split(t,mode,'shared')[1];N=math.ceil(hrs*60)
        if d['brake coils']:
            d['brake coils']=4*w;d['brake conversion']=4*w*(1/.82-1)
        else:d['supply loss']=quiescent
        d['branch breaker']=0;total=sum(d.values())+spare;total+=(total/40)**2*.00625
        for i in range(N):
            amp,v=screen('U',ah,total,health,sag,r)
            if v<40.15 or amp>22.5:return False
            ah+=amp*hrs/N
    a,v=screen('U',1.25*ah,(172+395)/.82,health,sag,r)
    return ah<=15.6 and v>=40.15 and a<=22.5
 lo=0.;hi=35.
 for i in range(26):
    mid=(hi+lo)/2
    if check_coil(mid):lo=mid
    else:hi=mid
 targets.append(dict(route=route,env=env,stationary_W=quiescent,extra_D_W=spare,max_per_wheel_if_feasible=lo if check_coil(0)else '',zero_feasible=int(check_coil(0)),rating=0))
write('thresholds',targets)
