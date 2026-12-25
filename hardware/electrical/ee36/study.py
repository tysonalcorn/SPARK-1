"""EE36. Offline design comparisons only. Python 3.11+, no external modules."""
import csv,math,sys
from pathlib import Path
from itertools import product
assert __debug__
out=Path(sys.argv[1])
out.mkdir(exist_ok=False)
def emit(table,headers,data):
    cols=headers.split()
    with (out/(table+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(cols+['release'])
        for row in data:
            assert len(row)==len(cols),row
            w.writerow([round(v,6) if type(v)==float else v for v in row]+[0])
# Reference allowance comes from G37 EE35 N20 case 91 plus 8 kg total change.
m0=100.3837493
H0=418.2453256
increment=.26379171-.169644
g=9.80665
y0=(2*H0/(.7*m0*g)-1)*(.7*238+.3*171)
# nominal Wh, battery kg, planning A, case V ceiling, proxy OCV derating floor, local hold-off
packs={'N40':(1920,11.1,20,54.6,42,38),'DT21':(1017.6,5,40,54.6,42,38),
       'N20':(960,5.3,10,54.6,42,38),'E30':(1536,15.5,30,57.6,48,44.8)}
ratio=7360/247
k=.167*ratio*.85
cap=min(34,7.6*k)
r=.07
fr=.055
def traction(m,y,f):
    W=m*g
    H=f*W/2*(1+y/(238*f+171*(1-f)))
    L=W*f-H
    assert H>=L>0
    h=.00635
    reach=math.sqrt(r*r-(r-h)**2)
    a,b=[1.5*F*(reach+fr*r/f) for F in (H,L)]
    asym=1.5*(H*reach+fr*W*r)
    mu=(reach+fr*(r-h)/f)/(r-h-fr*reach/f)
    speed=.060/(r-h)
    pair_dc=(a+b)*speed/(.85*.90)
    i2=3*((a/k)**2+(b/k)**2)
    decel=m*(.3+.02*g)+22.2
    c=fr*W/L
    weak=(reach+c*(r-h))/((r-h)-c*reach)
    return [H,L,a,b,asym,asym/k,cap-asym,asym/(.167*ratio*7.6),mu,
            .35*L-decel,.238*decel,pair_dc+.20*i2,pair_dc+.40*i2,weak,decel*(.238+y/1000)+22.2*.31]
assert abs(traction(m0,y0,.7)[4]-23.9616015)<1e-5
wheel=[]
for p,(_,kg,*_) in packs.items():
    m=m0+kg-5.3+increment
    for f in (.7,.9):
        for y in [y0*m0/m,50.]:
            wheel.append([p,m,f,y,*traction(m,y,f)])
extra=traction(110,80,.70)
assert abs(extra[4]-28.7854249)<1e-5 and abs(extra[-1]-31.2963323)<1e-5
wheel.append(['G37_fixture',110,.7,80,*extra])
emit('wheel','id kg driven_share side_mm heavy_N light_N proportional_Nm light_Nm asymmetric_Nm asymmetric_Arms margin_Nm min_gear_eff pitch_mu light_stop_margin_N axle_yaw_Nm pair_DC_020_W pair_DC_040_W weak_drag_mu weak_stop_yaw_Nm',wheel)
# Loads downstream of local DC regulators. All duties and efficiencies are assumptions, not measured results.
services=[('Pi5',12),('SSD',5),('D455',5),('two_C1',2.6),('L12_rangers',.64*3.3),
          ('fans_IO_imu_audio',7),('Pi4',8),('eye_and_camera_static',6)]
emit('aux','component W_target',services)
upper=sum(w for _,w in services)/.85+15
arm=117.888589
# EE35-derived stress keeps the 6 W diagnostic load plus 116 W envelope and added sensors.
hi_u=116+1.3/.85+5+27*.04*3.3/.85+6
def levels(p,mode):
    m=m0+packs[p][1]-5.3+increment
    high=mode=='envelope'
    u=hi_u if high else upper
    brake=57.85 if high else 55
    relay=14
    wheelaux=20
    # Keep logic diagnostic provision in u. Add controller idle input on enabled axes.
    move=u+brake+relay+wheelaux
    active=12
    i=fr*m*g*r/(2*k)
    minimum=fr*m*g*.06/(.85*.9)+6*.2*i*i
    roll=85*m/64.33761744 if high else max(minimum+20,30*m/m0)
    turn=150 if high else 80*m/m0
    lip=traction(m,50,.9)[-3 if high else -4]+20
    branch=move/.9+active
    powers={'stand':u/.90,'roll':branch+roll,'turn':branch+turn,
            'lip':branch+lip,'contact':(u+relay)/.90+arm,
            'illegal_union':branch+max(roll,turn,lip)+arm,
            'rated_pair_floor':branch+800,'boot':150,'regrant':220 if high else 150,
            'close':60,'export':60,'scan':(u+20)/.9}
    return [u,move,minimum,roll,turn,lip],powers
def line(P,V,R):
    D=V**2-4*R*P
    if D<0:return None
    i=2*P/(V+math.sqrt(D))
    return i,V-i*R,i*i*R,i*V
power=[]
load=[]
for p,(wh,kg,A,vtop,low,vfloor) in packs.items():
    for mode in ('efficient','envelope'):
        totals,P=levels(p,mode)
        load.append([p,mode,*totals,240-totals[1],*list(P.values())])
        for V,R in [(low+4,.20),(low,.35)]:
            for label,w in P.items():
                result=line(w,V,R)
                ceiling=min((V-vfloor)/R,A)
                ok=bool(result and result[0]<=A and result[1]>=vfloor and
                        (label not in ['turn','lip','roll','illegal_union','rated_pair_floor'] or totals[1]<=240))
                power.append([p,mode,V,R,label,w,ceiling*(V-ceiling*R),*(result or ['collapse']*4),int(ok)])
emit('power','id demand OCV loop_ohm phase terminal_W planning_ceiling_W source_A loaded_V loss_W chemical_W electrical_screen',power)
emit('loads','id demand idle24_W active24_W level_physics_W roll_pair_W turn_pair_W sill_pair_W service_headroom_W '+' '.join(k+'_W' for k in P),load)
# Each phase is unique. Recovery is one planned movement per leg. Reserve is unavailable.
cross=(2*math.hypot(900,100)+630+100)/60
assert abs(cross-42.3512838)<.0001
turn=180/10
gross=(4701.852+25)/60
elevator=(630+100)/60
assert elevator<60
rate=(848*480*4*15+2*5000*16+20000)*1.15
def phases(rooms,rides,revisit,total_r,delayed,late,final,profile):
    high=profile=='envelope'
    passes=2*(rooms+revisit)
    # One uninterrupted moving sweep then a dwell per scan in the efficient target.
    # Motion grant overhead for restarting from each extra dwell is included below.
    frac=1 if high else .4
    grant=30 if high or profile=="long_grants" else 10
    path=gross if profile!='short' else cross
    assert path>=cross-.01
    n=passes+2*rides
    return [
       ('cold_boot',1,180,'boot'),('localize',1,300,'stand'),
       ('corridor_between_rooms',rooms,60,'roll'),
       ('door_contact',passes,30,'contact'),('door_wait',passes,5,'stand'),
       ('door_traverse',passes,path-2,'roll'),('door_sill',passes,2,'lip'),
       ('door_turns',passes,turn,'turn'),('room_move_scan',rooms,150*frac,'roll'),
       ('room_park_scan',rooms,150*(1-frac),'scan'),('process',rooms,60,'stand'),
       ('lift_approach_and_exit',rides*2,60-elevator,'roll'),
       ('lift_flat_cross',rides*2,elevator-2,'roll'),('lift_sill',rides*2,2,'lip'),
       ('buttons',rides*2,20,'contact'),('wait_ride',rides,360 if delayed else 120,'stand'),
       ('revisit_move',revisit,180*frac,'roll'),('revisit_park',revisit,180*(1-frac),'scan'),
       ('contact_motion_transition',n,grant,'regrant'),
       ('scan_resume',rooms+revisit,grant,'regrant'),
       ('ride_resume',rides,grant,'regrant'),
       ('additional_pause',int(late),1800,'stand'),('to_safe_stage',1,480,'roll'),
       ('review',1,300,'stand'),('export',int(final),rate*(24*210+total_r*180)/60e6,'export'),
       ('isolate',1,120,'close')]
stats=[]
ledger=[]
rows=[]
for p,(wh,kg,A,vmax,low,vfloor) in packs.items():
    for n in ([1,2] if p in ('N20','DT21') else [1]):
        for plan in ('regular','delayed'):
            delayed=plan=='delayed'
            nr=6 if delayed else 3
            splits=[(24,3,nr)] if n==1 else [(12,1,nr//2),(12,2,nr-nr//2)]
            for profile in ['short','full','long_grants','envelope']:
                mode='envelope' if profile=='envelope' else 'efficient'
                state,L=levels(p,mode)
                if profile=="long_grants": L["regrant"]=220
                for V,R in [(low+4,.2),(low,.35)]:
                    for delay_at in (range(1,n+1) if delayed else [0]):
                        minutes=(n-1)*10
                        used=[]
                        screens=[]
                        phases_count=0
                        for idx,(rooms,rides,revisit) in enumerate(splits,1):
                            terminal=chem=seconds=0
                            key=[p,n,plan,profile,V,R,delay_at]
                            ok=True
                            raw=phases(rooms,rides,revisit,nr,delayed,idx==delay_at,idx==n,profile)
                            for label,count,t,motion in raw:
                                if count*t==0:continue
                                dt=count*t
                                w=L[motion]
                                i,u,loss,draw=line(w,V,R)
                                ok &= i<=A and u>=vfloor and (motion not in ('roll','turn','lip') or state[1]<=240)
                                terminal+=dt*w/3600
                                chem+=dt*draw/3600
                                seconds+=dt
                                if p in ('N40','DT21') and V==low and (n==2 or p=='N40') and delay_at==n and delayed:
                                    ledger.append(key+[idx,label,motion,count,t,dt,w,loss,dt*draw/3600,chem])
                                phases_count+=1
                            rows.append(key+[idx,rooms,rides,revisit,seconds/60,terminal,chem,.6*wh-chem,int(ok)])
                            minutes+=seconds/60
                            used.append(chem)
                            screens.append(ok)
                        stats.append(key+[minutes,sum(used),max(used),wh*.75,wh*.15,wh*.6,wh*.6-max(used),max(used)/.60,
                                          int(max(used)<=wh*.6),int(all(screens))])
prefix='id starts mission route OCV loop_ohm delay_on_leg '
emit('mission',prefix+'elapsed_min all_Wh max_leg_Wh usable_Wh reserve_Wh dispatch_Wh margin_Wh min_nameplate_Wh energy_only electrical_only',stats)
emit('legs',prefix+'leg rooms lift_trips revisits elapsed_min terminal_Wh chemical_Wh margin_Wh electrical_only',rows)
emit('phases',prefix+'leg segment load count each_s total_s pack_W resistive_loss_W segment_Wh cumulative_Wh',ledger)
# Balance two starts against a delay on either leg by choosing a prearranged hub on floor 2.
# Keep 8 rooms per floor, 3 revisits per leg and a separate final export on leg 2.
balance=[]
for p in ['DT21','N20']:
    wh,kg,A,vmax,low,vfloor=packs[p]
    for profile in ['full','long_grants']:
        state,L=levels(p,'efficient')
        if profile=='long_grants': L['regrant']=220
        for split in range(9,16):
            worst=[]
            for j,rooms in enumerate((split,24-split),1):
                raw=phases(rooms,j,3,6,True,True,j==2,profile)
                peak=sum(n*t*line(L[k],low,.35)[3]/3600 for label,n,t,k in raw)
                worst.append(peak)
            balance.append([p,profile,split,24-split,*worst,wh*.60-max(worst),int(max(worst)<=wh*.6)])
emit('staging','id profile before after leg1_if_delay_Wh leg2_if_delay_Wh worst_margin_Wh energy',balance)
# Reproduction checks and single-parameter break-even for the longest uninterrupted mission.
sens=[]
for p in packs:
    wh,kg,A,vmax,low,vfloor=packs[p]
    state,L=levels(p,'efficient')
    raw=phases(24,3,6,6,True,True,True,'full')
    assert sum(n for label,n,t,k in raw if k=='regrant')==99
    assert sum(n for label,n,t,k in raw if label=='door_sill')==60
    assert sum(n for label,n,t,k in raw if label=='lift_sill')==6
    def energy(extra=0,grant=10,pull=150):
        return sum(n*(grant if k=='regrant' else t)*line((pull if k=='regrant' else L[k])+extra,low,.35)[3]/3600
                   for _,n,t,k in raw)
    base=energy()
    assert abs(base-next(t[8] for t in stats if t[:7]==[p,1,'delayed','full',low,.35,1]))<1e-6
    allowed=(wh*.60-energy(grant=0))*3600/(99*line(220,low,.35)[3])
    lo,hi=0,100
    for _ in range(48):
        mid=(lo+hi)/2
        if energy(extra=mid)<=wh*.60:lo=mid
        else:hi=mid
    sens.append([p,base,energy(extra=10),energy(grant=30,pull=220),wh*.6,lo if base<=wh*.6 else 'none',
                 allowed if allowed>0 else 'none',base/(wh*.8)])
emit('sensitivity','id full_Wh plus10W_Wh grants30s220W_Wh dispatch_Wh added_W_ceiling grant_sec_at220W minimum_usable_fraction',sens)
assert len(stats)==112
# Absolute electrical fixture for the matching G37 110 kg challenge.
# Same support equations, all drag on heavy wheel, full lip and 70% driven.
def challenge():
    H,L=extra[:2]
    W=110*g
    detail=[]
    for case,h,v in [('pivot_no_scrub',0,.238*math.pi/18),('level',0,.06),('edge',.00635,.06)]:
        b=.07-h
        x=math.sqrt(.07**2-b*b)
        torque=1.5*(H*x+.055*W*.07)
        t2=1.5*L*x
        speed=ratio*v/b*30/math.pi
        for res in (.2,.4):
            copper=3*res*((torque/k)**2+(t2/k)**2)
            pair=(torque+t2)*v/b/.85/.9+copper+20
            if case=='edge':
                assert abs(torque-28.7854249)<1e-5
            for mode in ('efficient','envelope'):
                service,levels0=levels('N40',mode)
                # Gross service and inverter idle separate from assumed 20 W pair overhead.
                load=pair+service[1]/.90+12
                for V in (42,40):
                    i,u,q,battery=line(load,V,.35)
                    detail.append([case,speed,torque,t2,torque/k,t2/k,res,copper,pair,mode,load,V,i,u,q,int(i<=20 and u>=38)])
    assert abs(detail[-2][10]-392.750148)<.01, detail[-2]
    emit('fixture','duty motor_rpm heavy_Nm light_Nm heavy_Arms light_Arms R_eff copper_W pair_W service terminal_W OCV DC_A bus_V harness_and_cell_W voltage_current_only',detail)
challenge()
# Worst leg timing and grant count for the candidate 13/11 attended alternative.
balanced=[]
for p in ('DT21','N20'):
    for n in (1,2):
        peak=0
        for j,rooms in enumerate((13,11),1):
            raw=phases(rooms,j,3,6,True,j==n,j==2,'full')
            state,L=levels(p,'efficient')
            energy=seconds=0
            for segment,count,dur,key0 in raw:
                energy+=count*dur*line(L[key0],42,.35)[3]/3600
                seconds+=count*dur
            balanced.append([p,n,j,rooms,j,3,seconds/60,energy,.60*packs[p][0]-energy])
emit('balanced','id delay_on_leg leg rooms lifts revisits minutes pack_Wh margin_Wh',balanced)
# Verify every case balances both itinerary and pack accounting.
for t in stats:
    group=[r for r in rows if r[:7]==t[:7]]
    assert len(group)==t[1] and sum(r[8] for r in group)==24 and sum(r[9] for r in group)==3
    assert sum(r[10] for r in group)==(3 if t[2]=='regular' else 6)
    assert abs(sum(r[13] for r in group)-t[8])<1e-8
    assert abs(t[13]-min(r[14] for r in group))<1e-8
    assert abs(sum(r[11] for r in group)+10*(t[1]-1)-t[7])<1e-8
print(len(stats),'balanced itineraries')

# Split overturning models must remain separate. No vertical reaction assigned twice.
roll=[]
for m,y,casters in product((80,90,100,110),(50,80),('shared','drive_only')):
    W=m*g
    D=.7*238+(.3*171 if casters=='shared' else 0)
    heavy=.35*W*(1+y/D)
    light=.7*W-heavy
    x=math.sqrt(.07**2-.06365**2)
    T=1.5*(heavy*x+.055*r*W)
    T2=1.5*light*x
    c=.055*W/light
    F=m*(.3+.02*g)+22.2
    gap=.35*light-F
    yaw=F*(.238+y/1000)+22.2*.31
    # Gross electrical at .4 effective phase coefficient plus the high service envelope.
    pair=(T+T2)*.06/.06365/.85/.9+1.2*((T/k)**2+(T2/k)**2)+20
    service=levels('N40','envelope')[0][1]
    load=pair+service/.9+12
    amps,bus,_,_=line(load,42,.35)
    roll.append([m,y,casters,heavy,light,T,T/k,(x+c*.06365)/(.06365-x*c),gap,yaw,pair,load,amps,bus,int(gap>=0)])
assert sum(z[-1] for z in roll if z[1]==80 and z[2]=='drive_only')==0
assert sum(z[-1] for z in roll if z[1]==50 and z[2]=='drive_only')==4
emit('overturn','kg offset_mm load_model heavy_N light_N high_Nm high_Arms weak_mu light_stop_margin_N yaw_Nm pair_W terminal_W battery_A loaded_V stop_force_only',roll)
