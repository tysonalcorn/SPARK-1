"""SPARK-1 EE35. Original engineering simulation. No device control."""
import csv
import hashlib
import io
from itertools import product
from math import sqrt, pi
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
assert __debug__


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def read(f):
    with f.open() as stream:
        return list(csv.DictReader(stream))


def emit(out, name, cols, rows):
    with (out/(name+'.csv')).open('x', newline='') as stream:
        w = csv.writer(stream, lineterminator='\n')
        w.writerow(cols.split()+['release'])
        for row in rows:
            assert len(row) == len(cols.split())
            w.writerow([round(i, 7) if isinstance(i, float) else i for i in row]+[0])


def inputs(source, out):
    assert digest(source) == '539d92cc1c57610002ee669fc1be5f37bf88c7bfe80c57d0ad2f6296aabd821f'
    with zipfile.ZipFile(source) as z:
        def table(name):
            return csv.DictReader(io.StringIO(z.read('hardware/electrical/survey34/'+name+'.csv').decode()))
        bases = [[r[key] for key in 'G35_row0 tier base credit hardware_allow_kg kg'.split()]
                 for r in table('integrated') if r['kind']=='cassette' and float(r['aux_W'])>6 and r['duty']=='onestart']
        assert len(bases)==48 and len({r[0] for r in bases})==48
        mech,up=map(Path,sys.argv[3:5])
        assert digest(mech)=='ace91fe417b19da2d2efdbbdc48cb73d66e7bbeff7c679ce37de10587480fe76'
        assert digest(up)=='6853a80b7b227e425a49f047e059df8f4f26f9ec8cf53e407b2095e2bfe7f75b'
        def fromzip(file,key):
            with zipfile.ZipFile(file) as archive:
                return list(csv.DictReader(io.StringIO(archive.read(key).decode())))
        g=fromzip(mech,'studies/g35/results/mission.csv')
        d=fromzip(up,'studies/g36/results/delta.csv')
        m=fromzip(up,'studies/g36/results/mission.csv')
        assert abs(float(m[2]['extra_seconds'])-28*41.9346)<1e-4
        assert abs(float(m[3]['extra_seconds'])-28*96.3642)<1e-4
        assert all(abs(float(t['net_add_kg'])-.0417953)<1e-6 for t in d)
        for b in bases:
            ref=g[int(b[0])]
            assert abs(float(b[-1])-float(ref['kg'])-2.01558)<1e-4
            b.extend([ref['kg'],ref['y']])
        emit(out, 'basis', 'G35_row0 tier base credit original_hw_allow_kg EE34_kg ref_kg ref_y', bases)
        profiles = []
        for r in table('mission'):
            if r['mode']=='all':
                continue
            name=r['revision']
            if name.startswith('G35_cassette_2_'):
                key=name.removeprefix('G35_cassette_2_')
            elif name in ('34_delayed2_leg1','34_delayed2_leg2','G35_fixed_0_delayed','G35_fixed_0_export'):
                key=name
            else:
                continue
            profiles.append([key]+[r[c] for c in 'phase events each_s mode capture_min'.split()])
        assert len(profiles)==17*19, len(profiles)
        emit(out, 'timing', 'leg phase n s_each mode capture_min', profiles)


def rail(power, voc, r):
    # Stable high-voltage constant-power solution. No claim of transient stability.
    assert voc**2 > 4*r*power
    i=2*power/(voc+sqrt(voc**2-4*r*power))
    v=voc-r*i
    assert abs(power-v*i)<1e-7
    return i,v,voc*i


plans={
    'regular2':['regularA','regularB'],
    'delayed2':['34_delayed2_leg1','34_delayed2_leg2'],
    'delayed3':['delayA','delayBC','delayBC'],
    'late3':['delayA','delayBC','delayBC30_export'],
    'late4_all':['short'+x+'30_export' for x in 'ABCD'],
    'late4_worse':['short'+x+'30_export' for x in ('A','B','C2','D')],
    'one':['G35_fixed_0_delayed'],
    'one_export':['G35_fixed_0_export']
}
PACKS={'N15':(720,4.1,7.5,15),'N20':(960,5.3,10,20)}
# A purpose-designed cassette is required in either case. Extras are sensitivities only.
fixed={'controller':.215,'CD10':.52,'clamp':.079,'dump_heat_mount':.30,
       'wheel_brakes':2.4,'SW60B_pair':.436}
L11=.169644
SENSORS=15*.040*5/.85
UPPER=116+1.3/.85+5+SENSORS
CROSS=(2*sqrt(900**2+100**2)+630+100)/60
LIFT=(630+100)/60
APPROACH=96.3642+(630-605)/60
PILOT=14+6  # incremental contactors and diagnostics. Other interlock losses stay in upper.
COIL=2*25*1.10
ACTIVE=9  # 150 mA at 60 V envelope, independent of scaled motor allowance
ARM=233.888589-116


def architecture(pack, kg, eff=.90):
    drive=85*kg/64.33761744
    standby=(UPPER+6)/eff
    moving=(UPPER+PILOT+COIL)/eff+ACTIVE+drive
    contact=(UPPER+PILOT)/eff+ARM
    return drive,dict(stand=standby,roll=moving,contact=contact,
                      scrub=moving-drive+150,fault=moving+ARM,boot=150,secure=60,export=60,restart=220)


def study(source,out):
    assert digest(ROOT/'BOM.csv')=='5f50574148171629cc54b30f80777dc9c4de240417d5c4955c954813700c8107'
    assert digest(ROOT/'procurement/orders.csv')=='dd6ac40b3adf6be0aa82cfc37b8086a716e99d420e183e05d6c0d3387874868c'
    assert len(read(ROOT/'procurement/orders.csv'))==193
    refs=out if source else HERE
    legs={}
    for r in read(refs/'timing.csv'):
        legs.setdefault(r['leg'],[]).append((r['phase'],float(r['n']),float(r['s_each']),r['mode']))
    for name,plan in plans.items():
        assert sum(n for leg in plan for ph,n,_,_ in legs[leg] if ph=='room_scan')==24
    challenged=[]
    wheel=[]
    doors=[]
    samples=[]
    for lifts in (0,2,3):
        # Two visits of four rooms on each floor, one revisit per sortie.
        new=[]
        for ph,count,duration,mode in legs['shortA30_export']:
            n={'corridor':4,'ordinary_door_contact':8,'room_scan':4,'verify_and_process':4,
               'lift_approach':lifts,'lift_exit_relocalize':lifts,'lift_wait_and_ride':lifts,
               'call_and_floor':2*lifts,'revisit_scan':1,'revisit_contacts':2,'door_wait':10,
               'isolated_restarts':2*(4+1+lifts)}.get(ph,count)
            if mode=='export':
                duration=(4*210+180)*(848*480*4*15+2*5000*16+20000)*1.15/60e6
            new.append((ph,n,duration,mode))
        legs['four'+str(lifts)]=new
    plans['late6_all']=['four'+str(lifts) for lifts in (0,0,2,2,3,3)]
    for name,plan in plans.items():
        assert sum(n for leg in plan for ph,n,_,_ in legs[leg] if ph=='room_scan')==24
    masses,bus,phases,missions,performance,brakes,stress=[],[],[],[],[],[],[]
    for r,pack in product(read(refs/'basis.csv'),PACKS):
        n=int(r['G35_row0'])
        wh,bat,limit,maxi=PACKS[pack]
        old=float(r['EE34_kg'])
        high=float(r['original_hw_allow_kg'])>.1
        mount,passive,guard=(.55,1.6,1.5) if high else (.25,.7,.5)
        kg=old-4.5+bat+mount+passive+guard+sum(fixed.values())+.0417953+L11
        masses.append([n,pack,old,-4.5,bat,mount,passive,guard,*fixed.values(),.0417953,L11,kg])
        drive,p=architecture(pack,kg)
        oldmass=float(r['ref_kg'])
        # Assume balanced wheel hardware, assign 120 mm lateral offset to incremental upper
        # equipment and 60 mm to service changes. Include a more adverse second case.
        for ecc in (0,120):
            for axle,lip,model in product((.5,.7,.9),(0,.003,.00635),('WD140','MW250','MW250plus4')):
                radius,track,torque,added=(.07,236,10.63,0) if model=='WD140' else (
                    .06,244,16,4 if model=='MW250plus4' else 0)
                gross=kg+added
                offset=(oldmass*abs(float(r['ref_y']))+(old-oldmass+L11)*120+.0417953*60+
                        (kg-old-.0417953-L11)*ecc)/gross
                load=9.80665*gross*axle*(1+offset/(axle*track+(1-axle)*171))/2
                b=radius-lip
                arm=sqrt(radius**2-b*b)
                need=1.5*load*(arm+.055*radius)
                gross_drag=1.5*load*(arm+.055*radius/axle)
                wheel.append([n,pack,model,gross,ecc,offset,axle,lip,load,need,torque,
                              torque-need,(arm+.055*b)/(b-.055*arm),int(need<=torque),gross_drag,torque-gross_drag,int(gross_drag<=torque)])
        for increment in (0,4):
            rolling,new=architecture(pack,kg+increment)
            for load in ('roll','scrub','fault'):
                i,v,w=rail(new[load],42,.35)
                challenged.append([n,pack,increment,kg+increment,load,rolling,new[load],i,v,w,
                                   limit*(42-.35*limit)-new[load],int(i<=limit and v>=38 and load!='fault')])
        for mode,voc,R in product(('stand','roll','contact','fault','scrub'),(54.6,48,46,42,40,39),(.20,.35)):
            power=p[mode]
            i,v,battery=rail(power,voc,R)
            on24=UPPER+(6 if mode=='stand' else PILOT)+(COIL if mode in ('roll','fault','scrub') else 0)
            ok=i<=limit and v>=38 and on24<=240
            bus.append([n,pack,kg,mode,voc,R,drive,on24,on24*(1/.9-1),power,i,v,battery,
                        i*i*R,limit,maxi,limit*(voc-R*limit)-power,int(ok),int(mode!='fault' and ok)])
        hours={}
        for leg,times in legs.items():
            whleg=sec=0
            for ph,events,each,mode in times:
                seconds=events*each
                # EE34 boot/start/shutdown/export already pack-side. Keep original branch isolation.
                w=p[mode]
                if mode in ('stand','roll','contact'):
                    w=rail(w,46,.35)[2]
                elif mode=='restart' and each==10:
                    w=150
                energy=w*seconds/3600
                whleg+=energy
                sec+=seconds
                if n in extremes:
                    phases.append([n,pack,leg,ph,events,each,mode,seconds,w,energy,whleg,.6*wh-whleg])
            hours[leg]=(sec/60,whleg)
        for name,plan in plans.items():
            t=sum(hours[key][0] for key in plan)
            loads=[hours[key][1] for key in plan]
            worst=plan[loads.index(max(loads))]
            for use in (.60,.75,.85):
                capacity=wh*use*.80
                missions.append([n,pack,kg,name,len(plan),use,t,t+(len(plan)-1)*10,
                                 sum(loads),max(loads),worst,wh*use,wh*use*.2,capacity,
                                 capacity-max(loads),max(loads)/(.8*wh),int(max(loads)<=capacity)])
        for plan,kind,ocv,frac in product(('regular2','delayed3','late3','late4_all','late6_all'),
                    ('included','one_return','all_crossings','all_routes'),(46,42),(0,.25)):
            durations=[]
            needs=[]
            for leg in plans[plan]:
                energy=seconds=0
                traversals=sum(ev for ph,ev,ds,mode in legs[leg] if ph in ('ordinary_door_contact','revisit_contacts'))
                lift_moves=2*sum(ev for ph,ev,ds,mode in legs[leg] if ph=='lift_approach')
                extra={'included':0,'one_return':2*APPROACH,
                       'all_crossings':traversals*CROSS+lift_moves*LIFT,
                       'all_routes':traversals*APPROACH+lift_moves*LIFT}[kind]
                for ph,events,dt,mode in legs[leg]+[('G36_added_circulation',1,extra,'roll')]:
                    w=p[mode]
                    if mode=='roll':
                        w=(1-frac)*rail(w,ocv,.35)[2]+frac*rail(p['scrub'],ocv,.35)[2]
                    elif mode in ('stand','contact'):
                        w=rail(w,ocv,.35)[2]
                    elif mode=='restart' and dt==10:
                        w=150
                    seconds+=dt*events
                    energy+=dt*events*w/3600
                    if (pack=='N20' and n==max_id and ocv==42 and frac==.25 and kind=='all_routes'):
                        samples.append([n,plan,len(needs)+1,leg,ph,events,dt,w,energy,.6*wh-energy])
                if kind=='included' and ocv==46 and frac==0:
                    assert abs(energy-hours[leg][1])<1e-7
                needs.append(energy)
                durations.append(seconds)
            doors.append([n,pack,plan,kind,ocv,frac,sum(durations)/60,sum(durations)/60+10*(len(needs)-1),
                          sum(needs),max(needs),.6*wh-max(needs),max(needs)/(.8*wh),int(max(needs)<=wh*.6)])
        for plan,ocv,res,frac in product(('regular2','delayed3','late3','late4_all'),(46,42),(.20,.35),(0,.10,.25,1)):
            leg_wh=[]
            for leg in plans[plan]:
                use=0
                for ph,count,duration,state in legs[leg]:
                    w=p[state]
                    if state=='roll':
                        w=(1-frac)*rail(w,ocv,res)[2]+frac*rail(p['scrub'],ocv,res)[2]
                    elif state in ('stand','contact'):
                        w=rail(w,ocv,res)[2]
                    elif state=='restart' and duration==10:
                        w=150
                    use+=w*count*duration/3600
                leg_wh.append(use)
            stress.append([n,pack,plan,ocv,res,frac,max(leg_wh),.6*wh-max(leg_wh),int(max(leg_wh)<=.6*wh)])
        for duty,rr,slope,acc,extraN,speed in [('level',.02,0,.15,0,.15),('drag',.08,0,.15,0,.15),
                ('slope',.04,.05,.15,0,.15),('scrub',.08,.05,.15,30,.10)]:
            force=kg*(9.81*(rr+slope)+acc)+extraN
            tau=.07*force
            k=.75*10.63/5.9
            hi,lo=(.6*tau/k,.4*tau/k)
            shaft=force*speed/.83
            # Sensitivity in W/A^2 referred to effective output current, not winding resistance.
            residual=drive-shaft-12
            for heat in (.5,1.5,3):
                demand=shaft+heat*(hi**2+lo**2)+12
                performance.append([n,pack,duty,kg,force,speed,60*speed/(.14*pi),.6*tau,hi,lo,shaft,
                                    heat,demand,drive,residual/(hi**2+lo**2),int(demand<=drive and hi<=5.9)])
        for grade,hold,active in product((0,.05,.0833), (0,22.2), (1,2)):
            f=grade*kg*9.81+hold
            # Illustrative full torque, no slip or wheel spin. Not a stopping-distance guarantee.
            dec=(8*active/.07-f)/kg
            brakes.append([n,pack,kg,grade,hold,active,.07*f,dec,.15*.15/(2*dec) if dec>0 else 'none',
                           8*active/.07/(.6*kg*9.81),8*active/.07*.55/(kg*9.81),int(.07*f<=8*active)])
    emit(out,'route_example','id mission leg_n timing phase count s_each pack_W accumulated_Wh remaining_dispatch_Wh',samples)
    emit(out,'routes','id pack mission addition OCV_V high_frac min_total elapsed10_min mission_Wh worst_start_Wh margin_Wh min_use energy_only',doors)
    emit(out,'mass_challenge','id pack extra_kg kg command roll_W terminal_W pack_A load_V source_W headroom_W current_voltage_only',challenged)
    emit(out,'wheel','id pack module kg new_lateral_mm cg_y_abs_mm driven_share lip_m heavy_N need_Nm nominal_Nm gap_Nm min_mu nominal_only pair_drag_Nm pair_margin_Nm pair_nominal_only',wheel)
    emit(out,'mass','id pack old_kg remove_kg battery_kg carrier_add_kg brake_mount_kg controls_kg '+' '.join(fixed)+' G36_kg L11_kg kg',masses)
    emit(out,'bus','id pack kg command OCV_V loop_ohm rolling_budget_W island_W island_heat_W bus_W pack_A Vload pack_W loss_W nominal_A max_A nominal_headroom_W nominal_screen normal_screen',bus)
    emit(out,'legs','id pack leg phase repetitions duration_s mode total_s pack_W phase_Wh cumulative_Wh margin75_Wh',phases)
    emit(out,'mission','id pack kg mission starts use energized_min elapsed10_min total_Wh max_leg_Wh worst_leg usable_Wh reserve_Wh dispatch_Wh margin_Wh min_usable_fraction energy_only',missions)
    emit(out,'stress','id pack mission OCV_V R_ohm frac_roll_at_150W worst_Wh margin75_Wh energy_only',stress)
    emit(out,'traction','id pack duty kg N m_s rpm heavy_Nm heavy_A light_A mech_in_W loss_W_A2 drive_W budget_W max_loss_W_A2 budget_only',performance)
    emit(out,'hold','id pack kg grade opposed_N brakes total_Nm decel_m_s2 ideal_stop_m traction_min_mu min_static_edge_m torque_only',brakes)
    edge=[]
    for h,load in product((.00635,.0127),(240,350,500,650)):
        torque=load*sqrt(.14*h-h*h)
        edge.append([h,load,torque,torque/(.75*10.63/5.9),10.63-torque,26.28-torque])
    emit(out,'sill','height_m wheel_N Nm estimate_A rated_gap_Nm five_s_gap_Nm',edge)
    head=[]
    for regulated,eff,load in product((18,23,24,25),(.8,.85),(49.75,54.725,60.691667,83.21)):
        i,v,w=rail(load/eff,regulated,.38212)
        head.append([regulated,eff,load,i,v,w,w-load/eff,int(i<=5),
                     int(i<=3.24 and w<=71.1 and regulated>=23),
                     int(i>3.96 or w>86.9 or regulated<23)])
    emit(out,'rotary','V eta load_W A delivered_V source_W heat_W catalog_only below_low_trip over_high_trip_or_uv',head)
    stats=[]
    for key,name in product(PACKS,plans):
        subset=[r for r in missions if r[1]==key and r[3]==name and r[5]==.75]
        assert len(subset)==48
        stats.append([key,name,len(subset),sum(r[-1] for r in subset),subset[0][6],subset[0][7],
                      min(r[8] for r in subset),max(r[8] for r in subset),min(r[14] for r in subset),
                      max(r[14] for r in subset),max(r[15] for r in subset)])
    emit(out,'summary','pack mission cases energy_only energized_min elapsed10_min min_Wh max_Wh min_margin_Wh max_margin_Wh worst_min_usable',stats)


if __name__=='__main__':
    target=Path(sys.argv[1])
    assert not target.resolve().is_relative_to(ROOT)
    target.mkdir(parents=True,exist_ok=False)
    archive=Path(sys.argv[2]) if len(sys.argv)>2 else None
    if archive:
        inputs(archive,target)
    data=read((target if archive else HERE)/'basis.csv')
    extremes={int(fn(data,key=lambda r:float(r['EE34_kg']))['G35_row0']) for fn in (min,max)}
    max_id=int(max(data,key=lambda r:float(r['EE34_kg']))['G35_row0'])
    study(None if not archive else True,target)
