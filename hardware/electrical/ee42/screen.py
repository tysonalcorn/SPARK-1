"""EE42. Offline energy and operating-envelope study only. No hardware I/O."""
from pathlib import Path
import sys,csv,hashlib,math,zipfile,io,itertools
source,mech,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
def archive(p,h):
    b=p.read_bytes()
    assert hashlib.sha256(b).hexdigest()==h,p
    return zipfile.ZipFile(io.BytesIO(b))
def rows(z,k):
    return list(csv.DictReader(io.StringIO(z.read(k).decode())))
def write(n,data):
    with (out/(n+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,list(data[0])+['release'],lineterminator='\n')
        w.writeheader()
        for q in data:w.writerow({k:round(v,7)if type(v)==float else v for k,v in q.items()}|{'release':0})
E=archive(source,'3e407c2a73d9e660bb6a7550ecae8698f26fd1b0e7f50395e1c0fa231f312c1c')
G=archive(mech,'945a8d8f1d6f1f5208367fa0bce4766e393c8aa8fc7ced64d73f604b588e0078')
def gr(k):return rows(G,'studies/g41/results/'+k+'.csv')
def er(k):return rows(E,'hardware/electrical/ee41/mission/'+k+'.csv')
W=gr('passive-window')
floor=max(float(q['constant_floor'])for q in W if q['y']=='0.05')
ceiling=min(float(q['no_slip_ceiling'])for q in W if q['y']=='0.05')
assert floor>ceiling
stop=[r for r in gr('stop-summary') if r['fault']=='one side'and float(r['lip_mm'])==0 and float(r['y'])==.05 and not float(r['contact'])]
assert len(stop)==1 and int(stop[0]['total'])==48 and int(stop[0]['balanced'])==0
write('mech',[dict(archive='G41',y_mm=50,floor_Nm=floor,no_slip_ceiling_Nm=ceiling,delta_Nm=ceiling-floor,balanced=0,one_side=48)])
# kg, kg payload, height, full-load or headline h, reference width, length
bases={'MP400':(70,100,411,10,559,590),'RB1':(30,50,251,6,500,500),
       'LD60':(62,60,383,12,500,698),'LD90':(62,90,383,12,500,698),
       'LD90x':(62,90,383,15,500,698),'LD250':(148,250,380,10,720,969),'OSH60':(60,60,339,6,524,524),'OSH100':(75,100,246,8,480,617),
       'Poseidon':(80,150,320,8,520,570),'Poseidon2':(95,150,316,8,600,690)}
# nominal dispatch basis Wh, bare kg, normal A reference (not authorization), conservative case mm
packs={'N30':(1440,8.1,15,263,239,87),'N40':(1920,11.1,20,300,171,144),
       'N50':(2400,13.8,25,298,206,145),'N60':(2880,16.6,30,313,247,148),
       'LT':(2376,21.3,90,364,250,211),'ICpair':(2592,30,100,260,360,265)}
# time-aligned EE41 payload plus separate energy-owner marker for base
events=er('events')
def route(profile):
    return [dict(phase=r['phase'],state=r['state'],seconds=float(r['seconds']),payload_W=float(r['independent_payload_W'])) for r in events if r['pack']=='N40' and r['profile']==profile]
def split(profile,k,firstwait,leg):
    revisit=k if leg==1 else 6-k
    move=1 if profile=='high'else .4
    doors=2*(12+revisit)
    x=730/60
    t=[180,300 if leg==1 else 420,480,720,30*doors,5*doors+80,
       (4726.852/60-2)*doors,doors*2,18*doors,1800*move,1800*(1-move),720,
       4*(60-x),4*(x-2),8,80,1320,revisit*180*move,revisit*180*(1-move),
       (doors+4+12+revisit+2+8+2)*30,1800*(firstwait if leg==1 else 1-firstwait),120,
       240,120,480,300,2885.86152*(leg==2),120]
    return [q|dict(seconds=s)for q,s in zip(route(profile),t,strict=True)]
def energy(w,R,ocv=42,loss=0):
    # Fixed series loss reserve only on the independent DC path when specified
    a=ocv-loss
    assert a*a>4*R*w
    I=2*w/(a+math.sqrt(a*a-4*R*w))
    return I,ocv-(loss+I*R),I*ocv,I*I*R
def trip(profile,ph,R,loss,extra):
    data=[]
    for e in ph:
        w=e['payload_W']+extra
        I,V,P,Q=energy(w,R,42,loss)
        data.append(dict(profile=profile,phase=e['phase'],state=e['state'],seconds=e['seconds'],
          load_W=w,amps=I,net_V=V,heat_W=Q,loss_W=loss*I,Wh=P*e['seconds']/3600))
    a=[r for r in data if r['seconds']>0]
    return data,dict(minutes=sum(r['seconds']for r in a)/60,Wh=sum(r['Wh']for r in a),
         amps=max(r['amps']for r in a),min_V=min(r['net_V']for r in a),hot_W=max(r['heat_W']for r in a),
         resistive_Wh=sum(r['heat_W']*r['seconds']/3600 for r in a),
         protection_Wh=sum(r['loss_W']*r['seconds']/3600 for r in a))
nominal={'MP400':1200,'RB1':720,'LD60':1843.2,'LD90':1843.2,'LD90x':1843.2,'LD250':1843.2}
def base(name,profile,ph,plan,leg,usable):
    h=sum(t['seconds']for t in ph)/3600
    active=sum(t['seconds']for t in ph if t['state'] in ['roll','lip','turn','arm','resume','boot'])/3600
    h0=bases[name][3]; T=h0*usable*.8
    stop=(T-active)/(h-active)
    # The two 48 V families use one 30 Ah equivalent as a reference only.
    return dict(base=name,profile=profile,plan=plan,leg=leg,usable=usable,all_h=h,
      exposed_h=active,other_h=h-active,proxy_available_h=T,
      required_h=h/(usable*.8),max_other_fraction=stop,expectation_at_half_h=T-active-.5*(h-active),
      nameplate_proxy_Wh=nominal.get(name,1440),average_ceiling_W=nominal.get(name,1440)*usable*.8/h)
A=[];B=[];C=[];S=[];J=[];P=[];L=[];norm=[]
for p in ('combined','high'):
    ph=route(p)
    _,q=trip(p,ph,.35,0,0)
    check=[r for r in er('sorties') if r['pack']=='N40'and r['profile']==p and
           float(r['ohm'])==.35 and float(r['overhead_W'])==10 and float(r['traction_scale'])==1 and float(r['allowance_kg'])==0][0]
    assert abs(float(check['independent_payload_Wh'])-q['Wh'])<.0001
    for r,drop,extra in itertools.product((.15,.35),(0,1),(0,10)):
        phases,v=trip(p,ph,r,drop,extra)
        if drop==1 and extra==0 and r==.35:A.extend(phases)
        for k,(wh,m,I,*_) in packs.items():
            B.append(dict(profile=p,pack=k,ohm=r,allowance_V=drop,extra_W=extra,**v,
                margin75=wh*.60-v['Wh'],margin70=wh*.56-v['Wh'],margin65=wh*.52-v['Wh'],
                nominal_ref_A=I,current_only=int(v['amps']<=min(18.8,I)),floor_only=int(v['min_V']>=40)))
    for name,u in itertools.product(bases,(.75,1.0)):
        C.append(base(name,p,ph,'continuous',0,u))
    for k,w in itertools.product(range(7),(0,1)):
        seg=[split(p,k,w,leg)for leg in (1,2)]
        v=[trip(p,s,.35,1,0)[1]for s in seg]
        assert abs(sum(t['minutes']for t in v)-534.211892)<.001
        for name in ['N30','N40','N50','N60']:
            cap=packs[name][0]*.60
            S.append(dict(profile=p,pack=name,first_revisits=k,first_wait=w,
                leg1_Wh=v[0]['Wh'],leg2_Wh=v[1]['Wh'],least_Wh=cap-max(t['Wh']for t in v),
                lowest_V=min(t['min_V']for t in v),ideal_payload_recharge_h=v[0]['Wh']/(54.6*(3 if name=='N30'else 10))))
        for name,j in itertools.product(bases,(1,2)):
            J.append(dict(first_revisits=k,first_wait=w,**base(name,p,seg[j-1],'attended',j,.75)))
write('phase',A);write('payload',B);write('base',C);write('split',S);write('split_base',J)
for pack,(wh,kg,limit,l,w,h)in packs.items():
    for name,(bm,rating,deck,hours,width,length) in bases.items():
        # Gross challenge 110 kg is a prior calculation boundary only. No presumed allowable working load.
        L.append(dict(pack=pack,base=name,pack_kg=kg,base_kg=bm,payload_remaining_kg=rating-kg,
           kg_to_old_challenge=110-bm-kg,bare_top_mm=deck+h,
           post_width_margin_mm=230-w,case_l=l,case_w=w,case_h=h,
           width_residual_mm=813-max(width,580),extra_base_length_mm=max(0,length-630)))
        for upper,zupper,offset,fixture in itertools.product((20,40,55,70),(.72,.85),(0,.08),(3,6)):
            zpack=(deck+h/2)/1000
            M=bm+kg+upper+fixture
            zlow=(kg*zpack+fixture*deck/1000+upper*zupper)/M
            P.append(dict(pack=pack,base=name,other_upper_kg=upper,other_z=zupper,other_y=offset,structure_kg=fixture,
              total_kg=M,payload_residual=rating-kg-upper-fixture,ideal_y_mm=1000*offset*upper/M,
              z_low_mm=1000*zlow,z_high_mm=1000*zlow+bm*deck/M))
write('mass',L);write('moments',P)
V=[]
for p in ('combined','high'):
    for delta,R in itertools.product((0,10),(.15,.35)):
        peak=max(u['payload_W']for u in route(p)if u['seconds'])+delta
        for loss in (0,1):
            terminal=40+loss
            I=peak/40
            V.append(dict(profile=p,extra_W=delta,series_V=loss,path_R=R,needed_W=peak,
                amps_at_floor=I,min_ocv=terminal+R*I,resistance_ceiling_42V=(42-terminal)/I,
                usable_headroom_W=(42-terminal)*40/R-peak,resistive_W=I*I*R,
                blocker_W=loss*I,illustrative_loss_if_output90_W=peak/9))
write('floor',V)
for p in ('combined','high'):
 print('N60',next(r for r in B if (r['pack'],r['profile'],r['ohm'],r['allowance_V'],r['extra_W'])==('N60',p,.35,1,0)))
 print('8h',next(r for r in C if (r['base'],r['profile'],r['usable'])==('OSH100',p,.75)))
 for k in ('N30','N40','N50','N60'):
    a=[v['least_Wh']for v in S if (v['profile'],v['pack'])==(p,k)]
    print(k,min(a),max(a),sum(t>=0 for t in a))
print('G41',floor,ceiling)

# Do not credit ORing with isolation or interruption. Target independent electronics only.
low=[]
for p,R,delta in itertools.product(('combined','high'),(.15,.35),(0,10)):
    ph=route(p)
    x,v=trip(p,ph,R,.20,delta+1)
    low.append(dict(profile=p,R=R,extra_W=delta,constant_loss_budget_W=1,
             series_allowance_V=.2,**v,margin_N50=1440-v['Wh'],margin_N60=1728-v['Wh'],
             ceiling_R_at42=1.8*40/max(r['load_W']for r in x)))
write('loss_target',low)
# Cross-check dispatch if no manipulation loads are placed on base supply.
z=[]
for name,p,k,first in itertools.product(bases,('combined','high'),('N30','N40','N50','N60'),(0,1)):
    q=[r for r in S if (r['profile'],r['pack'],r['first_wait'])==(p,k,first)]
    for x in q:
        pair=[r for r in J if (r['base'],r['profile'],r['first_revisits'],r['first_wait'])==(name,p,x['first_revisits'],first)]
        assert len(pair)==2
        h=bases[name][3]*.60
        z.append(dict(base=name,profile=p,pack=k,wait_first=first,revisit_first=x['first_revisits'],
          payload_margin_Wh=x['least_Wh'],long_leg_h=max(r['all_h']for r in pair),base_time_margin_h=h-max(r['all_h']for r in pair),
          energy_time_only=int(x['least_Wh']>=0 and all(r['all_h']<=h for r in pair)),
          cold_payload_kg=packs[k][1],powered_minutes=60*sum(r['all_h']for r in pair)))
write('attended',z)

M=[]
for p,baseid in itertools.product(('combined','high'),bases):
    ph=route(p)
    assert [r['phase']for r in ph[-3:]]==['review','authorized export','isolate']
    st=base(baseid,p,ph[:-3],'independently secured post-retreat',0,.75)
    M.append(st|dict(station_minutes=sum(u['seconds']for u in ph[-3:])/60,all_payload_minutes=sum(u['seconds']for u in ph)/60,
                     margin_active_clock_min=60*(st['proxy_available_h']-st['all_h'])))
write('parked_export',M)
