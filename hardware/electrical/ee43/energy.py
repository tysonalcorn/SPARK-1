"""EE43. Separate OEM mobility and payload clocks. Offline arithmetic only."""
from controlled import *
from itertools import product
from math import sqrt,ceil
src,dst=map(Path,sys.argv[1:])
e=archive(input_bytes(src,'SPARK-1-EE42-review.zip'))
g=archive(input_bytes(src,'SPARK-1-G42-frozen.zip'))
l=archive(input_bytes(src,'SPARK-1-L20-review.zip'))
write(dst,'inputs',[dict(file=n,sha256=v)for n,v in pins.items()])
def ee(k):return read(e.read('hardware/electrical/ee42/data/'+k+'.csv'))
def gm(k):return read(g.read('studies/g42/results/'+k+'.csv'))
for k in ('compare','traction','stop-demand'):
    assert hashlib.sha256(g.read('studies/g42/results/'+k+'.csv')).hexdigest().encode() in e.read('hardware/electrical/ee42/g42check.py')
neck=sum(float(r['g'])for r in read(l.read('all-mass.csv'))if not r['role'].startswith('bench'))/1000
plate=sum(float(r['g'])for r in gm('adapter') if r['id']=='adapter'or r['id'].endswith('_end'))/1000
posts=sum(float(r['g'])for r in gm('adapter')if r['id'].startswith('post') and not r['id'].endswith('_end'))/1000
base=70
assert abs(neck-8.505291)<1e-5 and abs(plate-3.3733583)<1e-6 and abs(posts-.80512)<1e-5
mass=[]
for k,(wh,kg,x,y,z,*_) in packs.items():
    old=40-plate-5.5-kg
    full=40-plate-posts-neck-kg
    for frame in (0,3,6):
        mass.append(dict(case=k,Wh=wh,kg=kg,guarded_x=x+6,guarded_y=y+6,guarded_z=z+6,
          centered_edge_mm=(330-x-6)/2,post_gap_each_mm=(230-y-6)/2,old_remaining_5p5=old,
          plate_screws=plate,posts=posts,L20_above_receiver=neck,remaining_110=full,
          regulator_provision=1.4,other_structure_allowance=frame,regulated_remaining_110=full-1.4-frame,
          regulated_remaining_90=full-1.4-frame-20,regulated_remaining_125=full-1.4-frame+15))
write(dst,'mass',mass)
line=[];st=[]
for m in [20,40,55,70]:
    ts=[x for x in gm('traction') if float(x['upper_kg'])==m]
    stp=[x for x in gm('stop-demand') if float(x['upper_kg'])==m and float(x['speed'])==.06]
    assert len(ts)==288 and len(stp)==192
    st.append(dict(added=m,total=base+m,passes=sum(int(x['screen'])for x in ts),cases=len(ts),
     mechanical_W=max(float(x['wheel_power_W'])for x in ts),min_ratio=min(float(x['ratio'])for x in ts),
     max_distance_m=max(float(x['stop'])for x in stp),stop_cases=len(stp)))
write(dst,'drive',st)
def phases(profile):
    q='combined' if profile=='combined' else 'high'
    v=[x for x in ee('phase')if x['profile']==q]
    assert len(v)==28
    levels={x['phase']:float(x['load_W'])for x in v}
    if profile=='cell':
        # 30-minute placeholder. Only 2 metres motion. One extra start allowance. No contact work.
        v=[dict(phase=x,state=y,seconds=t) for x,y,t in [('start','boot',180),('localize','wait',300),('interroom','roll',2/.06),
           ('stationary scan','scan',900),('restart','resume',30),('hold','wait',1800-180-300-2/.06-900-30-120),('isolate','close',120)]]
    for x in v:
        tag=x['phase'];t=float(x['seconds']);w=levels[tag]
        if not t:continue
        if profile in ('stress','cell') and tag in ('moving scan','moving revisit'):w=levels['stationary scan']
        if profile=='stress'and tag in ('door path','door sill'):w=levels['door contact']
        extra=10 if profile in ('stress','cell') else 0
        yield (tag,t,w+extra,x['state'] in ('boot','roll','turn','resume','arm','lip'))
def solve(power,oc,r,loss=1):
    assert (oc-loss)**2>4*r*power
    i=2*power/(oc-loss+sqrt((oc-loss)**2-4*r*power))
    v=oc-loss-r*i
    return v,i,i*oc
def estimate(segments,ocv,r,eff):
    total=peak=heat=0; low=100
    for tag,t,w,a in segments:
        v,i,p=solve(w/eff,ocv,r)
        total+=t*p/3600
        peak=max(peak,i);heat=max(heat,p-w);low=min(low,v)
        assert abs(p-w/eff-i-i*i*r)<1.e-6
    return total,peak,low,heat
profiles=('cell','combined','high','stress')
bus=[];oem=[];A=[];budget=[];raw=[]
for profile in profiles:
    events=list(phases(profile))
    hrs=sum(a[1] for a in events)/3600
    assert abs(hrs*60-(30 if profile=='cell'else 469.3785587))<1e-5
    run=sum(a[1]for a in events if a[3])/3600
    park=0 if profile=='cell' else sum(t for q,t,w,a in events if q in ('review','authorized export','isolate'))/3600
    for tag,t,w,a in events:
        v,i,p=solve(w/.90,42,.35)
        line.append(dict(profile=profile,phase=tag,seconds=t,base_active=int(a),rail_W=w,
                    rail_Wh=w*t/3600,Vin=v,amps=i,regulator_heat_W=w*(1/.9-1),source_Wh=p*t/3600))
    out=sum(w*t/3600 for _,t,w,a in events)
    peak=max(w for _,t,w,a in events)
    wh,I,V,Q=estimate(events,42,.35,1.)
    if profile!='cell':assert abs(wh-{'combined':961.83194,'high':1391.28199,'stress':1710.18086}[profile])<1e-4
    raw.append(dict(profile=profile,h=hrs,base_active=run,other=hrs-run,rail_Wh=out,peak_W=peak,bypass_Wh=wh,min_bypass_V=V,
           Rmax_40=(42-1-40)*40/peak,ideal_needed_Wh=out/.6,Wh_per_kg_needed_5kg=out/.6/5))
    for end in ([0,park] if park else [0]):
        duration=hrs-end;remaining=duration-run
        for moving,idle in product([90,120,150,180],[30,60,90]):
            used=moving*run+idle*remaining
            oem.append(dict(profile=profile,secured_off_min=end*60,elapsed_min=duration*60,active_h=run,other_h=remaining,
                active_W=moving,other_W=idle,active_A24=moving/24,other_A24=idle/24,Wh=used,margin_Wh=720-used,
                max_average_W=720/duration,max_other_W=(720-run*moving)/remaining,required_24V_Ah=used/(.6*24),
                rated_clock_margin_min=60*(6-duration),rated10_other_fraction=(6-run)/remaining))
    for k,(nameplate,kg,x,y,z,nom,cont,pulse,oc,cut)in packs.items():
        for r,eta in product([.15,.35],[.85,.90,.92]):
            energy,ip,vp,hot=estimate(events,oc,r,eta)
            conv=peak*(1/eta-1)
            # R lumps cell and harness. Source terminal could lie anywhere between V+1 and OCV.
            bus.append(dict(profile=profile,pack=k,R=r,eff=eta,OCV=oc,Wh=energy,rail_Wh=out,converter_Wh=out*(1/eta-1),
             other_loss_Wh=energy-out/eta,peak_A=ip,peak_total_loss_W=hot,converter_W=conv,loaded_V=vp,
             input_range_margin=vp-33.6,cutoff_margin_bound=vp+1-cut if cut else 'unknown',
             margin_to_nom_A=nom-ip if nom else 'unknown',margin_to_cont_A=cont-ip,
             output_current_A=peak/48,derated_output_margin_W=432-peak,
             dispatch_Wh=.6*nameplate,margin_Wh=.6*nameplate-energy,margin65=.52*nameplate-energy,
             equivalent_packs_energy_only=ceil(energy/(.6*nameplate)),min_nameplate=energy/.60,
             max_allowed_rail_ratio_ideal=.60*nameplate/out))
            if profile=='stress'and eta==.90 and r==.35:
                lo=0;hi=1
                for _ in range(40):
                    mid=(lo+hi)/2
                    if estimate([(t,d,w*mid,a)for t,d,w,a in events],oc,r,eta)[0]>.6*nameplate:hi=mid
                    else:lo=mid
                budget.append(dict(pack=k,rail_Wh=out,required_Wh=energy,dispatch=.6*nameplate,shortfall_Wh=energy-.6*nameplate,
                 max_rail_W_ideal=nameplate*.6/hrs,scaled_average_W=out*lo/hrs,reduction_pct=100*(1-lo),
                 seconds_at_peak_margin=max(0,.6*nameplate-energy)*3600/(peak+hot),minimum_product_kg_at_pack_density=energy/.6/(nameplate/kg)))
for name,rows in [('phase',line),('totals',raw),('payload',bus),('oem',oem),('demand',budget)]:write(dst,name,rows)
for k,(wh,kg,x,y,z,nom,cont,pulse,oc,cut)in packs.items():
    for w,eta in product([240,300.9134257,432],[.85,.90]):
        if not cut:continue
        supply=cut-1
        i=w/(eta*supply)
        A.append(dict(pack=k,rail_W=w,eff=eta,cutoff_ref=cut,converter_V=supply,needed_A=i,
                 boundary_power_nom_W=nom*supply*eta,nominal_A_left=nom-i,continuous_A_left=cont-i,peak2s_A=pulse,
                 inrush_typ_A=30,inrush_sensitivity_A=pulse-30,max_path_ohm_to_33p6=(supply-33.6)*eta*33.6/w,
                 max_drop_ohm_nom=(supply-w/(eta*nom))/nom))
write(dst,'boundary',A)
print('source cross checks done, geometry rests with fit.py, release=0')
