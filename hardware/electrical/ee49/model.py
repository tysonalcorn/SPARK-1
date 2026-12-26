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
a=rows('mass')[0]
tr=[]
for k in 'UD':
 for q in [0,5,10,13,15.6,18]:
    for h,r,s in [(1,.035,.25),(.85,.035,.75),(.75,.06,2)]:
        for p in (325,660,825,1000):
            i,v=screen(k,q,p,h,s,r)
            tr.append(dict(pack=k,draw_Ah=q,health=h,wire_R=r,extra_sag_V=s,bus_W=p,Vref=curve(k,q/h),V=v,I=i,point=int(i<=22.5 and v>=40)))
write('curve',tr)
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
# Mechanical leading pair; extreme 24mm challenge treated separately. Retain exact G48 lipped force.
load=[];dc=[]
M=float(a['kg']);x=float(a['x']);y=float(a['y']);g=9.80665
for q in rows('lip'):
 if q['pose']!='park':continue
 for rr in [.04,.12,.24]:
    arm=sqrt(.135*float(q['h'])/1000-(float(q['h'])/1000)**2)
    l=.5+(x+13+float(q['shift']))/378
    a1=float(q['Nm']);a2=max(0,l-float(q['corner']))*arm*1.5*M*g
    k=75/68.4;shaft=(a1+a2)*.06/.0675;cu=3*rr*(a1*a1+a2*a2)/k**2
    watts=(shaft/.78+cu)/.85+160
    mkey=dict(model=q['model'],offset=q['shift'],h=q['h'],drag=q['drag'],Rphase=rr)
    load.append(mkey|dict(heavy=a1,other=a2,phaseA=a1/k,wheelW=shaft,copperW=cu,DCW=watts,torque_margin=23.6-a1))
    for source,reg in [('U',False),('D',False),('U',True)]:
        for AH in (13,15.6,18):
            p=watts if not reg else (watts-160)/.9+160
            i,v=screen(source,AH,p)
            # Do not use the 1008W nameplate below full input. 90% ceiling of rated as separate comparison above 42V.
            good=v>=40 and i<=22.5 and (not reg or (v>=42 and watts-160<=.9*1008))
            dc.append(mkey|dict(pack=source,reg=int(reg),drawn=AH,required=p,amps=i,volts=v,margin_A=22.5-i,margin_V=v-(42 if reg else 40),
                        added_W=p-watts,point_only=int(good)))
write('threshold',load);write('delivery',dc)
legs=[];summary=[]
choices=[('G48','U',0,0),('wide','D',0,0),('reg','U',1,0),('shield','U',0,12)]
for tag,k,reg,grow in choices:
 for ycase in ['prior','split50','split95']:
    for env,health,r,sag in [('chart',1,.035,.25),('service',.85,.035,.75),('cold',.75,.06,2)]:
        for rr in [.12,.24]:
            collect=defaultdict(list)
            for (mode,route,n,j),seq in jobs.items():
                if route=='survey'and n not in [1,3]:continue
                u=d=0;minutes=0;iu=idc=0;vu=vd=100;heatu=heatd=warm=0;bad='';valid=True
                for t in seq:
                    stage=t['stage'];dt=float(t['s'])/3600
                    uw=upper(t,mode,ycase)
                    dw=D[mode,stage,rr]+grow
                    if 'sill'in stage:dw=max(dw,next(b['DCW']for b in load if b['model']=='rigid-bound'and float(b['offset'])==0 and float(b['h'])==6.35 and float(b['drag'])==.055 and b['Rphase']==rr)+grow)
                    if route=='desk'and j==4:dw=0
                    # Only main motor power through SD1000, preserve isolated fixed control source.
                    extra=(max(0,dw-160)/9+9)if reg and dw else 0
                    N=math.ceil(dt*60)
                    for _ in range(N):
                        ai,av=screen('U',u,uw,health,sag,r);bi,bv=screen(k,d,dw+extra,health,sag,r)
                        if min(av,bv)<39.2 or max(ai,bi)>30:valid=False;bad=bad or 'outside_chart_or_cutoff';break
                        if (av<40.14 or bv<40 or max(ai,bi)>22.5 or (reg and dw>160 and bv<42)):bad=bad or 'feed_limit'
                        minutes+=60*dt/N;u+=ai*dt/N;d+=bi*dt/N;warm+=extra*dt/N
                        heatu+=ai**2*r*dt/N;heatd+=bi**2*r*dt/N
                        iu=max(iu,ai);idc=max(idc,bi);vu=min(vu,av);vd=min(vd,bv)
                    if not valid:break
                key=dict(tag=tag,upper=ycase,condition=env,Rph=rr,mode=mode,route=route,legs=n)
                z1=key|dict(j=j,target_min=sum(float(t['s'])for t in seq)/60,minutes_sim=minutes,UA=u,DA=d,minU=vu,minD=vd,maxU=iu,maxD=idc,Uwire_Wh=heatu,Dwire_Wh=heatd,
                     regulator_loss_Wh=warm,full_trace=int(valid),limit=bad or 'within_sample_bounds')
                legs.append(z1);collect[mode,route,n].append(z1)
            for group,rows_ in collect.items():
                u=max(f['UA']for f in rows_);d=max(f['DA']for f in rows_);val=all(f['full_trace']for f in rows_)
                ok=all(f['limit']=='within_sample_bounds'for f in rows_)
                summary.append({b:rows_[0][b]for b in key}|dict(U=u if val else '',D=d if val else '',minV=min(min(f['minU'],f['minD'])for f in rows_),maxI=max(max(f['maxU'],f['maxD'])for f in rows_),
                    within=int(ok),satisfies156=int(ok and max(u,d)<=15.6),satisfies18=int(ok and max(u,d)<=18),uncompleted=int(not val)))
write('legs',legs);write('mission',summary)
for q in summary:
 if q['tag']=='G48'and q['upper']=='prior'and q['condition']=='service'and q['Rph']==.24 and q['mode']=='stress':
    print(q['route'],q['legs'],*(round(x,3)if type(x)==float else x for x in list(q.values())[-8:]))
# Remaining AM peak margin check against the full approved stack. Demand on arm and head is not estimated by average legs.
peak=[]
for health,r,s in [(1,.035,.25),(.85,.035,.75),(.75,.06,2)]:
 for ah in [0,13,15.6,18]:
    for name,yaw,ext,brake in [('prior',75.944,0,16.8),('eRob',0,196.8,12.4),('L26_50',0,50,12.4),('L26_95',0,95,12.4)]:
        e=curve('U',ah/health)-s-.2;v=e
        for _ in range(35):
            pa=(242+yaw)/.82/(v-.14);aux=(ext/.82+brake/.8)/(v-.14)if ext else 0
            hc=(129.94871795+(0 if ext else brake))/.81/(v-.14)
            i=pa+aux+hc+67.5/(v-.13)+13/v+.015
            v=e-i*r
        peak.append(dict(variant=name,health=health,drawn=ah,I=i,Vweak=v-.14,AM=pa,HC=hc,newrail=aux,margin9=9-pa,margin5p1=5.1-hc,margin40=v-.14-40))
write('upper',peak)
# Chopper and emergency-stop scale, no braking credit. Stop if overtemperature or saturation. 
dump=[];stops=[]
for V in [48,54.6,56,58,58.8,60,62.4]:
 for ext in [0,2.2,1.1]:
    i=V/4.7+(V/ext if ext else 0);w=i*V
    dump.append(dict(trigger=V,Raux=ext,A=i,W=w,amp_margin=40-i,margin_1s_W=1000-w,margin_5s_W=250-w,max_duty_plate=[30,60,100][[0,2.2,1.1].index(ext)]/w,
           remaining_to62p4_J_for10mF=.005*(62.4**2-V**2)))
for speed,a,delay,h in product([.03,.06,.12],[.05,.10],[.05,.15,.30],[0,.00635]):
 e=M*(speed**2/2+g*h);t=speed/(g*a)
 stops.append(dict(speed=speed,g=a,delay=delay,drop=h,runon_mm=(speed*delay+speed*t/2)*1000,duration=t,brake_J=e,mean_W=e/t,hold_N=a*g*M,wheel_pair_Nm=a*g*M*.0675/2))
write('dump',dump);write('stop',stops)
print('results',len(legs),len(summary),len(load),len(dc))
