"""Supplemental EE46A checks. Run python3 -B power/supplement.py beside recheck.py."""
import contextlib, io, math, csv, hashlib, zipfile
from collections import defaultdict
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()):
    import recheck as base
raw=(base.src/'SPARK-1-EE46A-review.zip').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='e751afed8d9888c8adbcd3b400eb54d46b76571c01e33422e30b16bc3a7ed420'
z=zipfile.ZipFile(io.BytesIO(raw))
def rows(key):
    return list(csv.DictReader(z.read('hardware/electrical/ee46a/tables/'+key+'.csv').decode().splitlines()))
def check(row, **kw):
    for name,num in kw.items():
        assert abs(float(row[name])-num)<2e-5,(row,name,num)
def peak(oc,arm,yaw,coil,growth):
    def demand(v):
        am=(arm+2+yaw)/.82/v
        hc=(129.94871795+coil)/.81/v
        return am+hc+67.5/(v+.01)+(10+growth)/(v+.14)+.015,am,hc
    a,b=20,oc
    for i in range(60):
        v=(a+b)/2
        if v+.34+.15*demand(v)[0] > oc: b=v
        else: a=v
    return v,*demand(v)
for row in rows('peak'):
    v,i,a,h=peak(*[float(row[k]) for k in ('ocv','arm','yaw')],0,float(row['growth']))
    check(row,terminal=v,total=i,margin9=9-a,margin10=10-i,margin20=20-i)
for row in rows('g46_peak'):
    p=row['load']
    arm=180 if p=='warm' else 240
    coil=float(row['nominal_or_growth_coil_W'])
    v,i,a,h=peak(float(row['ocv']),arm,base.yawW[p],coil,3)
    check(row,weak=v,total=i,AM=a,HC=h,HC_out_margin_at98=.98*151.2-129.94871795-coil,
          HC_50C_margin=5.1-h,AM_40C_margin=9-a)
    if row['ocv']=='42' and coil==14:
        print(f'{p} peak: V {v:.4f}, A {i:.4f}, arm {a:.4f}, HC {h:.4f}')
        for nominal in (False,True):
            lo,hi=40.,70.
            for _ in range(48):
                m=(lo+hi)/2
                V,I,A,H=peak(m,arm,base.yawW[p],coil,3)
                if V>=40 and A<=9 and I<=(10 if nominal else 20):hi=m
                else:lo=m
            print(f'  min OCV for V>=40, PA<=9 A, total<={10 if nominal else 20} A: {hi:.3f} V')
# Start at previously checked phase inputs. Only stationary periods lose yaw motor heat.
ph={(r['profile'],r['phase'],r['yaw']):r for r in base.table('phase',base.inputs)
    if r['hold']=='future' and r['separate']=='0'}
def stationary(w,p):
    if p=='stress':return max(w+9,w/.82)
    if w<46.08:return w+46.08/7
    eff=[.875,.915,.925,.935,.9375,.94,.94,.94,.938,.9365]
    x=w/46.08-1
    j=int(x)
    return w/(eff[j]+(eff[j+1]-eff[j])*(x-j))
led=defaultdict(list)
for r in base.table('ledger'):
    if not r['profile'].endswith('-future'):continue
    p=r['profile'].split('-')[0]
    q=ph[p,r['stage'],r['yaw']]
    original=float(r['upper_W'])
    on=int(r['yaw'])
    diff=14/.8 if on else stationary(float(q['arm_W'])+2,p)-float(q['AM_in'])
    led[p,r['route'],int(r['legs']),int(r['leg'])].append((float(r['s'])/3600,original,diff,float(r['drive_W']),on))
for brake in (False,True):
    totals=defaultdict(dict)
    for row in rows('g46_energy' if brake else 'amp_hours'):
        oc=float(row['OC' if brake else 'OCV'])
        g=float(row['growth' if brake else 'common_growth'])
        key=row['mode'],row['route'],int(row['n']),int(row['j'])
        h=u=d=w=0
        for dt,orig,diff,lower,on in led[key]:
            u+=base.current(orig+brake*diff+g,oc)*dt
            d+=base.current(lower+g,oc)*dt
            w+=dt*on*14
            h+=dt
        check(row,h=h,upper_Ah=u,drive_Ah=d)
        if brake:check(row,release_Wh=w,Umargin_Ah=12-u,Dmargin_Ah=12-d)
        else:check(row,U_reserve_Ah=12-u,D_reserve_Ah=12-d)
        totals[key[:3]+(oc,g)][key[3]]=(60*h,max(u,d))
    for row in rows('g46_continuation' if brake else 'continuity'):
        p,k,n,oc,g=row['mode'],row['route'],int(row['n']),float(row['oc']),float(row['growth'])
        rate=float(row['bulk_A' if brake else 'effective_A'])
        seq=totals[p,k,n,oc,g]
        ready=[0.,0.]
        now=stop=M=0.
        for j in range(1,n+1):
            mins,ah=seq[j]
            M=max(M,ah)
            now+=mins
            stop+=mins
            if j<n:
                now=max(now,ready[j%2])+20
                ready[(j-1)%2]=now+60*ah/rate+30
                stop+=20+60*ah/rate+30
        if brake:check(row,margin=12-M,margin65=10.4-M,recycle_min=now,recharge_min=stop)
        else:check(row,usable_margin_Ah=12-M,tighter_margin_Ah=10.4-M,recycle=now,stopped=stop)
        if brake and rate==3.75 and g==3 and oc in (42,52) and (k.startswith('mixed') or (k=='survey' and n==1) or (k=='late' and ((p,n) in [('warm',3),('stress',6)]))):
            print(f'{p} {k} x{n} {oc:.0f} V, {M:.3f} Ah, margins {12-M:+.3f}/{10.4-M:+.3f} Ah, {now:.2f} min, dispatch {M<=12}')
for name in ['peak','g46_peak','amp_hours','g46_energy','continuity','g46_continuation']:
    print(name,len(rows(name)),'matched')

