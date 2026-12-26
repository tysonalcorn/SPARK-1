"""Current head and split-domain extension. All inputs are local research records."""
from duty import *
from math import pi
# L22 controlled extract. Numerical facts only, no supplier drawings.
limits=(4.751543942,3.3373759068016002,3.775456414)
# Provisional numerical extracts from L22 mass.csv and head-limits.csv. See evidence.md for input digests.
# Reconcile 103 mm recommendation and L21 using full upper ledger, independent of the motor.
A=load('R46-trade')
D=rows(A.read('ledger.csv'))
old=next(x for x in D if x['group']=='head')
dry=D[-1]
nohead=float(dry['kg'])-float(old['kg'])
noheadJ=float(dry['moment_high_kgm_about_300mm'])-float(old['moment_high_kgm_about_300mm'])
previous=next(x for x in rows(G.read('studies/g43/results/hermes.csv')) if x['head']=='L21' and x['pack']=='N40'and x['z_mm']=='460'and float(x['carried_kg'])==.50 and float(x['unallocated_kg'])==10 and float(x['additional_control_kg'])==0)
l21=float(previous['high_kgm'])-.160*11.1-.315-1.5-noheadJ
# Plausible packaging allocation. New receiver, cover, motion arrest, OEM box not proven.
extra=[
 ('AM',1.19,585,'packing proxy'),('HC',.73,583,'packing proxy'),('B5',.29,577.5,'packing proxy'),
 ('carrier',238*296*3*2.7e-6,563.5,'flat solid Al proxy'),
 ('restraint and electrical guard',1.10,450,'target'),('stop controllers and protection',1.20,480,'target'),
 ('main compute storage peripherals',.45,620,'target'),('loom, terminal, thermal',.85,575,'target'),
 ('additional grip assembly',.25,930,'G43 palm assumption'),('passive capture and drives',.75,690,'target'),
 ('sensing, audio',.55,680,'target'),('remainder incl tray mounts and interfaces',1.0,525,'target')]
residual=10-sum(v[1]for v in extra)
assert residual>0
extra.append(('unassigned inside 10 kg',residual,450,'not spare payload'))
write('extra',[dict(item=tag,kg=m,z_mm=z,estimate=why) for tag,m,z,why in extra])
mass=[]
for name,hm,hj in [('L21',7.2325393,l21),('L22',limits[0],limits[1])]:
    for k,z in [('N20',425.5),('N25',427),('N30',426.5),('N40',458),('B60',461)]:
        pk=packs[k][1]
        for mode,ctrl,added,heat in [('uniform',0,0,0),('uniform',0,.5,0),('distributed',0,0,0),('distributed',1,.50,0),('distributed',1,.50,1),('distributed',2,.50,0)]:
            plate=(.254**2)*.009525*2700*heat
            aj=1.5 if mode=='uniform' else sum(m*(height-300)/1000 for _,m,height,_ in extra)
            total=60+nohead+hm+pk+.5+10+ctrl+added+plate
            J=noheadJ+hj+pk*(z-300)/1000+.315+aj+.2*ctrl+.62*added+.62*plate
            gap=11.82-J
            mass.append(dict(head=name,pack=k,pack_Z=z,account=mode,open_kgm=aj,extra_controller_kg=ctrl,neck_extra_kg=added,full_al_plate_kg=plate,
                  kg=total,gross_margin=110-total,combined_z=300-gap*1000/total,available_kgm=gap,cut_required_at940=max(0,-gap/.64),
                  allowable_open_Z=300+(gap+aj)*100,bare_base_limit=300-J*1000/60))
write('mass',mass)
# More efficient supply allocation under explicit conditional OEM accessory permission. No parallel connection.
heatrows=[]
for temp,rscale,kt,drive in [(25,1,.301,.9),(85,1,.269,.87),(85,1.1,.269*.9,.85),(155,1.1,.269*.9,.85)]:
    i=1.65/kt
    resistance=.55*(1+.00393*(temp-25))*rscale
    copper=1.5*i*i*resistance
    motor=(copper+1.65*pi/6)/drive
    heatrows.append(dict(temp_C=temp,kt=kt,Rll=resistance,shaft_rpm=5,winding_Arms=i,cu_W=copper,dc_W=motor,driver_W=motor*(1-drive),delta_at_Rth1p84_C=copper*1.84))
write('motor',heatrows)
def compute(case,offload,rec,delay,N,R,D,step,oc=42,delta=0,capture=False,hold=0,extra=False):
    events=times(N);events['hold']+=delay*60
    hours=effort=aux=maxA=tot=0
    max48=yawSec=rail=idle=net5=0
    for tag,sec in events.items():
        m=states(tag,case);mode=m['profile']
        drive=heatrows[step]['dc_W']
        f=m['yawfrac']
        if extra and tag in ('moving scan','moving revisit'):f=1.0
        yawSec+=f*sec
        # Acceleration, power reversal, dwell cooling and retained drag remain physical gates.
        bodyW=sum(r[mode]for r in loads[:2]) if offload=='cpu' else (m['body5'] if offload=='all5'else 0)
        # No power credit for isolation circuitry. Dedicated 30 W module conversion and 1 W allowance for supply supervision.
        pi=0 if not bodyW else bodyW/.82+1
        share=bodyW/(.80 if case in ('adverse','retained')else .86)
        # Preserve overhead. On the restart budget, arm48 is a generic burst pool.
        # For a true measured short burst, keep the remaining wait active at travel power with drive latch.
        during=sec if tag!='restart'else sec*rec/30
        added=sec-during
        eventWh=eventHeat=0
        for t,duty in [(during,True),(added,False)]:
            if not t:continue
            baseW=m['branch5W']-share+m['branch24W']+m['overhead']+delta
            arm=(m['arm48']if duty else 0)+2
            for flag,g in [(False,1-f),(True,f)]:
                if not g:continue
                tm=g*t/3600
                w48=arm+(drive if flag else hold)
                max48=max(w48,max48)
                am=max(2,w48/(.82 if case in ('adverse','retained')else .88))
                watts=baseW+am
                i,v=loaded(watts,oc,R,D)
                maxA=max(i,maxA)
                eventWh+=oc*i*tm
                eventHeat+=(oc*i-watts)*tm
                rail+=tm*watts
                net5+=pi*tm
                hours+=tm
                effort+=active[tag]*tm
                if tag in ('review','hold','isolate','ride and wait','door wait','yield'):idle+=oc*i*tm
        tot+=eventWh
        aux+=pi*sec/3600
        if capture:splitloads.append(dict(case=case,profile=offload,phase=tag,seconds=sec,offloaded_5V=bodyW,accessory_W=pi,yaw_s=f*sec,
                                 energy_Wh=eventWh,line_Wh=eventHeat,offloaded_input_Wh=pi*sec/3600))
    assert abs(aux-net5)<1e-5 and abs(hours*3600-sum(events.values()))<1.e-5
    base=32*hours+30*effort
    heavy=42*hours+61*effort
    return dict(h=hours,yaw_s=yawSec,peak48_W=max48,peak_pack_A=maxA,min_V=oc-R*maxA-D,pack_Wh=tot,wait_Wh=idle,distribution_Wh=tot-rail,
             OEM_extra_Wh=aux,base_Wh=base+aux,adverse_base_Wh=heavy+aux,adverse_base_margin=.60*44.8*29.4-heavy-aux)
replay=[];splitloads=[];short=[];higher=[]
for case,source,step in product(['managed','guarded','scan_yaw','no_latch','adverse','retained'],['independent','cpu','all5'],[0,1,2,3]):
    for label,R,D in [('target',.15,.2),('existing',.35,1)]:
        data=compute(case,source,30,0,24,R,D,step,capture=step==1 and label=='target')
        replay.append(dict(case=case,supply=source,path=label,thermal_index=step,**data,
             N25_Wh=720-data['pack_Wh'],N30_Wh=864-data['pack_Wh'],N40_Wh=1152-data['pack_Wh'],
             B60_nameplate_Wh=1728-data['pack_Wh'],B60_sensitivity_Wh=.6*2815-data['pack_Wh']))
write('application',replay);write('separate-phases',splitloads)
for case,source,rec in product(['managed','guarded','adverse'],['independent','cpu','all5'],[10,30]):
    for path,R,D in [('target',.15,.2),('existing',.35,1)]:
        values=[(N,compute(case,source,rec,0,N,R,D,1)) for N in range(3,25)]
        for k in ['N20','N25','N30','N40','B60']:
            def feasible(n,a):return a['pack_Wh']<=.6*packs[k][0]
            enough=[n for n,a in values if feasible(n,a)]
            enough_both=[n for n,a in values if feasible(n,a) and a['min_V']>=40 and a['adverse_base_margin']>=0]
            a=values[-1][1]
            short.append(dict(case=case,supply=source,burst_s=rec,path=path,pack=k,upper_max=max(enough or [0]),
                       joint_energy_and_voltage_max=max(enough_both or [0]),upper_balance=.6*packs[k][0]-a['pack_Wh'],
                       base_adverse_balance=a['adverse_base_margin'],min_V=a['min_V'],extra_nameplate_needed=max(0,a['pack_Wh']/.60-packs[k][0])))
write('shorter',short)
for case,source,extra_hold,delta in product(['managed','guarded'],['independent','cpu'],[0,30,60],[0,10]):
    r=compute(case,source,30,extra_hold,24,.15,.2,1,delta=delta)
    higher.append(dict(case=case,supply=source,extra_hold_min=extra_hold,added_W=delta,**r,upper_margin=1152-r['pack_Wh'],
                       upper_65pct_margin=.52*1920-r['pack_Wh'],upper_Rmax_for40=.15*(42-.2-40)*40/(r['peak_pack_A']*.15*r['min_V'])))
write('delays',higher)
print('mode, supply, N40 margin, OEM adverse, V, transferred Wh')
for r in replay:
    if r['thermal_index']==1 and r['path']=='target':print(r['case'],r['supply'],*[round(r[k],2)for k in ('N40_Wh','adverse_base_margin','min_V','OEM_extra_Wh')])

# R47 scan-only and full scan plus door and safety-facing views. Do not assume passive zero holding.
limits_rows=[]; other=[]
for case,use_extra in [('guarded',False),('scan_yaw',False),('guarded',True)]:
    kind='scan_and_interaction'if use_extra else case
    for src2 in ['cpu','independent']:
        for step in [1,2,3]:
            t=heatrows[step]
            eff=1-t['driver_W']/t['dc_W']
            def balance(i):
                return compute(case,src2,30,0,24,.15,.2,step,hold=1.5*t['Rll']*i*i/eff,extra=use_extra)
            lo,hi=0,12
            for _ in range(30):
                mid=(hi+lo)/2
                if balance(mid)['pack_Wh']>1152:hi=mid
                else:lo=mid
            for i in [0,1,2,3,4,t['winding_Arms']]:
                u=balance(i)
                limits_rows.append(dict(case=kind,source=src2,index=step,yaw_s=u['yaw_s'],moving_Arms=t['winding_Arms'],
                     stationary_Arms=i,stationary_Nm=i*t['kt'],standing_driver_W=1.5*t['Rll']*i*i/eff,
                     energy_limit_stationary_A=lo,energy_limit_Nm=lo*t['kt'],pack_Wh=u['pack_Wh'],N40_margin=1152-u['pack_Wh'],
                     OEM_adverse_margin=u['adverse_base_margin'],min_pack_V=u['min_V'],min_hours_charge_at546W=u['pack_Wh']/546))
write('yaw-hold',limits_rows)
# No shared charging or swaps in the principal mission. Two separate full overhead trips give a fallback.
for n,legs in [(12,2),(8,3),(6,4)]:
    for k,capW in [('N25',273),('N30',163.8),('N40',546)]:
        for source in ['independent','cpu']:
            for mode in ['guarded','adverse']:
                a=compute(mode,source,30,0,n,.15,.2,1,extra=True)
                Wh=a['pack_Wh']
                other.append(dict(pack=k,mode=mode,supply=source,rooms=n,legs=legs,h_per_trip=a['h'],total_h_before_stops=legs*a['h'],
                       leg_Wh=Wh,upper_margin=.6*packs[k][0]-Wh,min_pack_V=a['min_V'],ideal_hours_per_replenishment=Wh/capW,
                       OEM_extra_Wh=a['OEM_extra_Wh'],OEM_adverse_per_leg=a['adverse_base_Wh'],
                       OEM_single_dispatch_margin=.6*44.8*29.4-legs*a['adverse_base_Wh'],total_pack_kg_off_and_on=legs*packs[k][1]))
write('attended',other)
# Thermal index and conversion stress separate from winding phase currents.
stress=[]
for idx,a in enumerate(heatrows):
    for am in [118,180,240]:
        for s in ['cpu','independent']:
            raw=watts('5',6)-(17 if s=='cpu'else 0)
            h5=watts('5h',6)
            peak=[raw,watts('24',6)+h5/.78,am+a['dc_W']+2]
            p=sum(i/e for i,e in zip(peak,[.8,.81,.82]))+10
            ia,v=loaded(p,42,.15,.2)
            ib,b=loaded(p,42,.35,1)
            stress.append(dict(index=idx,arm_W=am,source=s,body5_peak=raw,gap5_W=58.8-raw,head_5W=h5,head_5A=h5/4.9,
                   controller24_W=peak[1],gap24_W=148.176-peak[1],arm48_W=peak[2],gap48_W=296.352-peak[2],
                   regulated_including_overhead=p,total_distributed_loss_W=p-sum(peak)+h5/.78-h5,
                   stressed_A=ia,target_V=v,old_V=b,old_A=ib,need_OCV_at40V=.15*p/40+40.2))
write('concurrency',stress)
