"""Design calculations only. Run after carrier.py. No devices accessed."""
from base import *
from collections import defaultdict
from itertools import product
from math import sqrt
mass=[];held=[];delta=[];jig=[]
D=read(O/'payload.csv')
def sub(label,kg,x,y,z):delta.append(dict(item=label,kg=float(kg),x=float(x),y=float(y),z=float(z)))
for q in rows('cart_mass'):
 if q['id'].startswith('D'):sub('retire_'+q['id'],-float(q['kg']),q['x'],q['y'],q['z'])
for src in ['port_delta']:
 for q in rows(src):
    if q['id'].startswith('U'):continue
    sub('retire_'+src+q['id'],-float(q['kg']),q['x'],q['y'],q['z'])
for q in read(O/'breakout.csv'):sub(q['id'],q['kg'],q['x'],q['y'],q['z'])
for q in D:sub('add_'+q['id'],q['kg'],q['x'],q['y'],q['z'])
sub('panel_only',.0244019446,0,0,923.827497)
def combine(ch):
 m=sum(float(t['kg'])for t in ch)
 return (m,*[sum(float(t['kg'])*float(t[i])for t in ch)/m for i in 'xyz'])
for t in rows('mass')[:5]:
 for h in [0,.12815350]:
    m,x,y,c=combine([t]+delta+[dict(kg=-h,x=0,y=0,z=903.0328)])
    mass.append(dict(pose=t['pose'],hub_credit=h,kg=m,x=x,y=y,z=c,margin110_kg=110-m))
mt,xt,yt,zt=combine(D)
for n in [0,60,80,85,90,100,130,180,240]:
 for support in ['both','backup','lost']:
    edge=339 if support=='lost'else 610
    jig.append(dict(kg=mt,x=xt,y=yt,z=zt,travel=n,under=support,edge=edge,projection_mm=edge-yt-n,each_tie_4g_N=mt*9.80665*4,
       bed_drop_mm={'both':.25,'backup':.75,'lost':''}[support],tip_or_release_proof=0))
write('delta_mass',delta);write('vehicle',mass);write('handling',jig)
print('carrier',mt,xt,yt,zt,'vehicle',mass[0])
M,x,y,c=[mass[0][v]for v in ['kg','x','y','z']];g=9.80665
# One axle crossing, with all drag applied to high corner as G47 does.
def corner(m,x,y,style,height=.00635,paired=2):
 l=.5+abs(x+13)/378;b=.5+abs(y)/472;p=l*b if style=='elastic'else min(l,b)
 a=sqrt(height*(.135-height));C=1.5*m*g
 return [C*(.055*.0675+p*a),C*(l-p)*a if paired==2 else 0,0,0]
def point(p,e,r):
 v=e-.2;d=v*v-4*p*r
 if d<0:return float('inf'),0
 i=2*p/(v+sqrt(d))
 return i,v-r*i
def drive(t,speed,rph,k,eff,aux,gear):
 im=[v/k for v in t]
 out=sum(t)*speed/.0675
 loss=3*sum(a*a for a in im)*rph
 return max(im),out,loss,(out/gear+loss)/eff+aux
pk=[];rails=[];rates=[];models=[];branches=[]
# comparison replicates G47 with measured dimensions, then uses a more conservative current proxy.
for test in ['G47','EE48']:
 for style,H,n,v,rr in product(['elastic','rigid'],[0,.003,.00635],[1,2],[.03,.06],[.04,.12,.24]):
    m,a,b=(106.6573062,9.49202866,-15.08893221)if test=='G47'else(M,x,y)
    t=corner(m,a,b,style,H,n)
    factor=23.6/19 if test=='G47' else 75/68.4
    phase,out,cu,p=drive(t,v,rr,factor,.90 if test=='G47'else .85,150 if test=='G47'else 160,1 if test=='G47'else .78)
    key=dict(test=test,style=style,H=H,n=n,v=v,phase_ohm=rr)
    pk.append(key|dict(T1=t[0],T2=t[1],peak_proxy_A=phase,shaft_W=out,cu_W=cu,bus_W=p,margin23p6=23.6-t[0],margin75=75-t[0]))
    for oc,r in [(42,.15),(44,.22),(46,.15),(49,.1),(58.8,.04)]:
        ia,vv=point(p,oc,r)
        imax=max(0,min(22.5,(oc-.2-40)/r))
        W=imax*(oc-.2-r*imax)
        rails.append(key|dict(OC=oc,path_ohm=r,bus_W=p,required_A=ia if vv else '',V=vv,loss_W=r*ia*ia if vv else '',cap_W=W,
         max_rph=(.85*(W-160)-out/.78)/(3*sum((w/factor)**2 for w in t)),margin_W=W-p,DC_only=int(p<=W)))
for t in [23.6,75]:
 for v in [.03,.06,283*math.pi*.135/60]:
    for rph in [.04,.12,.24]:
        ph,out,cu,p=drive([t]*4,v,rph,t/(19 if t==23.6 else 68.4),.85,160,.78)
        rates.append(dict(t=t,mps=v,rph=rph,phase_A=ph,total_shaft_W=out,loss_W=cu,bus_W=p,over_2500=int(p>2500),over_22p5_at46=int(p>954.5625)))
write('threshold',pk);write('source',rails);write('full',rates)
# Short circuits, contact temperature and cutoff tolerances require actual matched supplier and fixture evidence.
for oc,r in [(42,.15),(44,.22),(46,.15),(49,.1),(58.8,.04)]:
 for cap in [15,22.5,30,40,50]:
    imax=max(0,min(cap,(oc-.2-40)/r))
    v=oc-.2-imax*r;W=v*imax
    branches.append(dict(OC=oc,R=r,cap=cap,I=imax,V=v,P=W,heat_ohm_W=imax*imax*r,at_10awg_2m_hot_W=imax**2*.008,control_margin_V=v-33.6,dist_to62p4=62.4-oc))
write('headroom',branches)
# Upper demand with simultaneous stall budget, nominal sensitivities and thermal ceiling. No onboard firmware current limit.
upper=[]
for oc,r in product([42,44,45,46,47,48,54.6],[.04,.1,.15,.22]):
 for label,arm,yaw in [('warm',180,45.0836531),('stress',240,75.9439833)]:
    v=oc-.2
    for _ in range(100):
        ia=(arm+2+yaw)/.82/(v-.14);ih=(129.94871795+16.8)/.81/(v-.14);ib=54/.8/(v-.13)
        total=ia+ih+ib+13/v+.015
        v=oc-.2-r*total
    ok=min(22.5-total,9-ia,5.1-ih,v-.14-40)>0
    upper.append(dict(label=label,OC=oc,R=r,total=total,AM=ia,HC=ih,B5=ib,weak=v-.14,AM_margin_A=9-ia,HC_margin_A=5.1-ih,
         HC_98pct_output_margin_W=151.2*.98-129.94871795-16.8,point_only=int(ok)))
write('peak_upper',upper)
# Floors retained for unknown low-speed motor/control losses. Pivots are scrub estimates, not observed performance.
def duty(mode,event,floor,rr,shape):
 stress=mode=='stress';v=.06;R=.0675;W=M*g
 coil=20 if stress else 14;ctrl=50 if stress else 28;eta=.85 if stress else .90
 aux=ctrl+10+4*coil/.85
 if floor<85:return dict(peak=0,phase=0,aux=0,mech=0,cu=0,calc=0,legacy=floor+10,W=floor+10)
 f=W*((.055 if stress else .022)+(.02 if stress else 0))
 if event=='door path':f+=22.2
 if event=='restart':f+=M*(.3 if stress else .15)
 if event=='pivot':f+=W*(.35 if stress else .12)*.189/.236
 t=[f*R/4]*4
 if 'sill'in event:t=corner(M,x,y,shape)
 k=75/68.4
 phase,out,loss,p=drive(t,v,rr,k,eta,aux,.78)
 legacy=floor+4*coil/.85+10
 return dict(peak=max(t),phase=phase,aux=aux,mech=out,cu=loss,calc=p,legacy=legacy,W=max(p,legacy))
states=rows('stages')
for mode,event,w in sorted({(q['mode'],q['stage'],float(q['D_W']))for q in states}):
 for rr,shape in product([.04,.12,.24],['elastic','rigid']):
    models.append(dict(mode=mode,event=event,Rph=rr,split=shape)|duty(mode,event,w,rr,shape))
write('duty',models)
outings=[];results=[];continuations=[]
# Desk case is a chronological reordering of 'late' plus an extra U-only start/end. Do not count the old review twice.
jobs=defaultdict(list)
for q in states:
 key=q['mode'],q['route'],int(q['n']),int(q['j'])
 jobs[key].append(q)
for m in ['warm','stress']:
 seq=jobs[m,'late',3,3];desk={'review','authorized export'}
 for j in range(1,4):
    st=jobs[m,'late',3,j]
    jobs[m,'desk',4,j]=[q for q in st if q['stage']not in desk|{'isolate'}]+[q for q in st if q['stage']=='isolate']
 jobs[m,'desk',4,4]=[q for name in ['start','review','authorized export','isolate']for q in seq if q['stage']==name]
for code,du,dr,limit in [('B52',46,.15,18),('B52_low',44,.22,18),('B48',42,.15,18),('Grin',46,.15,11.88)]:
 for rr,shape in product([.04,.12,.24],['elastic','rigid']):
    bins=defaultdict(list)
    for (mo,route,n,j),trace in jobs.items():
        ux=dx=uh=dh=fh=pmax=0;ok=1;minv=100;minutes=0
        for q in trace:
            h=float(q['s'])/3600;u=float(q['U_W'])+10
            d=duty(mo,q['stage'],float(q['D_W']),rr,shape)['W']
            if route=='desk'and j==4:d=0
            ai,uv=point(u,46,.15);bi,dv=point(d,du,dr)
            if not dv:ok=0;break
            minutes+=h*60;ux+=ai*h;dx+=bi*h;uh+=ai*ai*.15*h;dh+=bi*bi*dr*h
            fh+=(float(q['coil_W'])>0)*h;minv=min(minv,dv);pmax=max(pmax,bi)
        id=dict(source=code,Rph=rr,load=shape,mode=mo,route=route,legs=n)
        ok=int(ok and minv>=40 and pmax<=22.5)
        t=id|dict(j=j,minutes=minutes,UA=ux,DA=dx,UWh=ux*46,DWh=dx*du,U_path_heat_Wh=uh,D_path_heat_Wh=dh,yaw_h=fh,minV=minv,maxA=pmax,
          D_point=ok,UM=18-ux,DM=limit-dx)
        outings.append(t);bins[mo,route,n].append(t)
    for (mo,route,n),arr in bins.items():
        arr.sort(key=lambda r:r['j'])
        t=arr[0];f={k:t[k] for k in id}
        u=max(r['UA']for r in arr);d=max(r['DA']for r in arr)
        m=sum(r['minutes']for r in arr)
        results.append(f|dict(min=m,U_Ah=u,D_Ah=d,U_margin=18-u,D_margin=limit-d,at52pct=int(u<=15.6 and d<=limit*15.6/18),
         D_peak=max(r['maxA']for r in arr),Dmin_V=min(r['minV']for r in arr),D_point=min(r['D_point']for r in arr),energy_only=int(u<=18 and d<=limit)))
        if code=='B52'and n>1 and rr==.12:
            # Independent chargers, 30 min per shutdown/service pause. No live handling. Charging only after service pause.
            mins=[r['minutes']for r in arr]
            for count in [1,2,n]:
                available=[0]*count;elapsed=wait=0
                for j,r in enumerate(arr):
                    if j:elapsed+=30
                    k=j%count;wait+=max(0,available[k]-elapsed);elapsed=max(available[k],elapsed)+mins[j]
                    available[k]=elapsed+30+max(r['UA'],r['DA'])/3.75*60+30
                continuations.append(f|dict(sets=count,all_power_min=m,attended_min=30*(n-1),charge_wait_min=wait,elapsed_min=elapsed,energy_only=int(u<=18 and d<=limit)))
write('legs',outings);write('mission',results);write('service',continuations)
assert all(t['minutes']>0 for t in outings)
for r in results:
 if r['source']=='B52'and r['Rph']==.12 and r['load']=='elastic'and (r['legs']in [1,3,4]or r['route']=='late'):print(r['mode'],r['route'],r['legs'],*[round(r[h],2)for h in ['min','U_Ah','D_Ah','D_peak','Dmin_V','D_point']])
