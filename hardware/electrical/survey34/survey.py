"""MIT | SPARK-1 offline sizing. No software stack or hardware communication."""
from math import sqrt,log
from pathlib import Path
from itertools import product
import argparse
import csv

ROOT=Path(__file__).resolve().parents[3]


def out():
    if not __debug__:
        raise RuntimeError('Assertions required')
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    d=p.parse_args().out.resolve()
    assert not d.is_relative_to(ROOT)
    d.mkdir(parents=True,exist_ok=False)
    return d


def dump(folder,name,header,rows):
    with (folder/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split()+['release'])
        for r in rows:
            assert len(r)==len(header.split()),r
            w.writerow([round(x,6) if isinstance(x,float) else x for x in r]+[0])


def amps(e,r,w):
    return 2*w/(e+sqrt(e*e-4*r*w))


def dc(e,r,eff,upper,drive):
    b=amps(23.37,.1,drive)
    raw=upper+23.37*b/eff
    i=amps(e,r,raw)
    heat=23.37*b*(1/eff-1)
    assert abs(e*i-upper-drive-heat-b*b*.1-i*i*r)<1e-5
    return e*i,i,e-i*r,23.37-b*.1,heat


def outing(n,lifts,rescans,kg,adverse=True,repeat=True,reset=30,field=True,transfer=0,extra_wait=0,aux=0,scanners=1):
    # Transfer speed is decimal MB/s. Zero means excluded, never automatic.
    r,eff=(.205,.84) if adverse else (.125,.89)
    roll=85*kg/64.33761744
    modes={k:dc(25.6,r,eff,u+aux,d)[0] for k,u,d in (
        ('roll',116,roll),('stand',116,0),('contact',233.888589,0))}
    modes.update(restart=220 if reset==30 else 150,boot=150,secure=60,export=60)
    times=[]
    def add(label,count,duration,state,record=False):
        t=count*duration
        times.append([label,count,duration,state,t,modes[state],t*modes[state]/3600,t if record else 0])
    visits=rescans if repeat else 0
    add('cold_host_boot',int(field),180,'boot')
    add('initial_localization',1,300,'stand')
    add('corridor',n,60,'roll')
    add('ordinary_door_contact',2*n,30,'contact')
    add('door_wait',2*(n+visits)*int(field),5,'stand')
    add('room_scan',n,150,'roll',True)
    add('verify_and_process',n,60,'stand',True)
    add('lift_approach',lifts,60,'roll')
    add('call_and_floor',lifts*2,20,'contact')
    add('lift_wait_and_ride',lifts,360 if adverse else 120,'stand')
    add('lift_exit_relocalize',lifts,60,'roll')
    add('revisit_scan',rescans,180,'roll',True)
    add('revisit_contacts',2*visits,30,'contact')
    add('isolated_restarts',2*(n+lifts+visits),reset,'restart')
    add('extra_delay',1,extra_wait*60,'stand')
    add('planned_retreat_to_staging',1,480,'roll')
    add('coverage_review',1,300,'stand')
    GB=sum(r[-1] for r in times)*(848*480*4*15+scanners*5000*16+20000)*1.15/1e9
    add('stationary_approved_export',int(transfer>0),GB*1000/transfer if transfer else 0,'export')
    add('checkpoint_and_powerdown',int(field),120,'secure')
    return times,sum(t[6] for t in times),sum(t[4] for t in times)/60,GB,roll


def profiles(folder):
    rows=[]
    bench=64.33761744
    # 78 kg is the rounded S33 heavier nominal mass with a trial pack substitution.
    cases=[('32_activity',False,False,0,False,bench,0),('32_quick',False,False,10,False,bench,0),
           ('32_slow_reset',False,False,30,False,bench,0),('32_delay',True,False,30,False,bench,0),
           ('33_revisit',False,True,10,False,bench,0),('33_delay',True,True,30,False,bench,0),
           ('34_fixed',True,True,30,True,78,0),('34_export',True,True,30,True,78,60),
           ('34_wide',True,True,30,True,89,0),('34_A60',True,True,30,True,75,0)]
    expected=[582.210499,604.710499,681.210499,770.38254,619.479113,817.790807]
    for j,(name,b,repeat,reset,field,kg,transfer) in enumerate(cases):
        a,w,t,g,d=outing(24,3,6 if b else 3,kg,b,repeat,reset,field,transfer)
        if j<6:
            assert abs(w-expected[j])<1e-5
        source=720 if j<6 else 1440 if name=='34_A60' else 1536
        cumulative=0
        for label,n,s,mode,z,p,q,h in a:
            cumulative+=q
            rows.append((name,kg,d,label,n,s,mode,z/60,p,q,h/60,cumulative,
                         source,source*.75,source*.15,source*.6,source*.6-cumulative))
        rows.append((name,kg,d,'TOTAL','','','all',t,w*60/t,w,sum(x[-1] for x in a)/60,w,
                     source,source*.75,source*.15,source*.6,source*.6-w))
    for label,regular,kg,starts,rsplit in [
            ('R33_regular',True,bench,2,(2,1)),('R33_delayed',False,bench,2,(4,2)),
            ('34_regular',True,71,2,(2,1)),('34_delayed2',False,71,2,(4,2)),
            ('34_delayed3',False,71,3,(2,2,2)),('34_REX',False,71,2,(3,3))]:
        label_Wh=1000 if label=='34_REX' else 720
        trips=[(8,0),(8,2),(8,2)] if starts==3 else ([(12,3),(12,3)] if label=='34_REX' else [(12,1),(12,2)])
        for idx,((rooms,lifts),rescans) in enumerate(zip(trips,rsplit,strict=True),1):
            name=label+'_leg'+str(idx)
            field=label.startswith('34')
            a,w,t,g,d=outing(rooms,lifts,rescans,kg,not regular,True,10 if regular else 30,field)
            cumulative=0
            for phase,n,s,mode,z,p,q,h in a:
                cumulative+=q
                rows.append((name,kg,d,phase,n,s,mode,z/60,p,q,h/60,cumulative,label_Wh,
                             label_Wh*.75,label_Wh*.15,label_Wh*.6,label_Wh*.6-cumulative))
            rows.append((name,kg,d,'TOTAL','','','all',t,w*60/t,w,sum(x[-1] for x in a)/60,w,
                         label_Wh,label_Wh*.75,label_Wh*.15,label_Wh*.6,label_Wh*.6-w))
    totals={r[0]:r[9] for r in rows if r[3]=='TOTAL'}
    assert abs(totals['R33_delayed_leg1']+totals['R33_delayed_leg2']-869.385667)<1e-5
    assert abs(totals['R33_regular_leg1']-335.020)<.001
    dump(folder,'mission','revision mass_kg drive_W phase events each_s mode minutes pack_W Wh capture_min cumulative_Wh label_Wh usable75_Wh reserve20_of_usable_Wh dispatch_Wh remaining_Wh',rows)
    return cases


def swaps(folder):
    rows=[]
    capacity=[]
    # kg includes a provisional receiver and guards, no mass credit for incomplete CAD.
    choices=[('LT60',1536,78,1),('A30',720,71,3),('A30wide',720,82,3),('A30AL',720,72,3),
             ('REX750',750,70,3),('REX1000',1000,71,2),('SWIB2440',1024,81,2),
             ('SWIB2420',512,77,3)]
    for pack,wh,kg,num in choices:
        for visits in (1,2,3):
            legs={1:[(24,3,6)],2:[(12,3,3)]*2,3:[(8,0,2),(8,2,2),(8,2,2)]}[visits]
            for i,(n,lifts,revisits) in enumerate(legs):
                a,w,t,g,d=outing(n,lifts,revisits,kg)
                if num==visits:
                    rows.append((pack,wh,kg,i+1,n,lifts,revisits,t,g,d,w,wh*.6-w,wh*.48-w))
            for u,offset,transfer,swap in product((.6,.75,.85),(0,30),(0,60),(5,10,20)):
                vals=[outing(n,lifts,v,kg,transfer=transfer,extra_wait=offset) for n,lifts,v in legs]
                maxWh=max(v[1] for v in vals)
                active=sum(v[2] for v in vals)
                capacity.append((pack,wh,kg,visits,visits-1,u,offset,transfer,swap,
                                 active,active+(visits-1)*swap,maxWh,maxWh/.8/wh,
                                 wh*u*.2,wh*u*.8,wh*u*.8-maxWh,int(wh*u*.8>=maxWh)))
    dump(folder,'outings','type Wh kg leg rooms lift_legs revisits active_min raw_GB drive_W required_Wh margin75_Wh margin60_Wh',rows)
    dump(folder,'swaps','type Wh kg starts spares usable extra_wait_min_per_leg offline_export_MBps dead_time_min_per_swap active_min elapsed_min worst_Wh minimum_usable_fraction reserve_Wh dispatch_Wh margin_Wh capacity_only',capacity)
    worst=[]
    for label,wh,kg,count in choices:
        for repeats,extra in product((2,3,6),(0,30,60)):
            n,l={1:(24,3),2:(12,3),3:(8,2)}[count]
            if count==1 and repeats!=6:
                continue
            a,w,t,g,d=outing(n,l,repeats,kg,extra_wait=extra)
            worst.append((label,count,n,l,repeats,extra,t,w,wh*.6-w,wh*.48-w))
    dump(folder,'stress','type starts rooms lifts revisits_on_worst_floor delay_min active_min worst_Wh margin75_Wh margin60_Wh',worst)


def limits(folder):
    rows=[]
    for E,r,kg in product((29.2,25.6,25.2,24,22.4),(.085,.125,.205),(64.33761744,70,71,75,78,82,89)):
        for state,upper,d in [('init',15,120),('roll',116,85*kg/64.33761744),
                              ('arm',233.888589,0),('forbidden',233.888589,85*kg/64.33761744)]:
            watts,i,v,b,h=dc(E,r,.84,upper,d)
            ref=state=='init'
            inside=i<=9.94 and v>=(21.5 if ref else 23) and b>=22 and state!='forbidden'
            rows.append((kg,E,r,state,upper,d,watts,i,v,b,h,int(inside),int(inside and (ref or d<=85))))
    dump(folder,'dc','kg E_V R_ohm mode upper_W load_W W pack_A loaded_V base_V conversion_heat_W dc_only with_drive_bound',rows)


def plan(folder):
    rows=[]
    for kg in (64.33761744,64.83761744,70,71,75,79,82):
        for regular,n1,z in product((True,False),range(9,16),(0,5,30)):
            k=3 if regular else 6
            for j in range(k+1):
                a=outing(n1,1,j,kg,not regular,True,10 if regular else 30,True,extra_wait=z)
                b=outing(24-n1,2,k-j,kg,not regular,True,10 if regular else 30,True,extra_wait=z)
                rows.append([kg,'regular' if regular else 'delayed',n1,j,z,a[1],b[1],a[2]+b[2],a[2]+b[2]+10,
                             max(a[1],b[1]),432-max(a[1],b[1]),345.6-max(a[1],b[1]),a[4]])
    dump(folder,'split','kg duty first_rooms first_revisits extra_min_each first_Wh second_Wh powered_min elapsed_10min_swap worst_Wh margin75_Wh margin60_Wh drive_W',rows)


def guards(folder):
    rows=[]
    for v,eta in product((18,20.5,22,23,25.6,29.4),(.8,.85,.9)):
        for label,iris,halo,pitch in [('normal',.65,.45,1.5),('child_bound',.882,.673,2.20/.99),
                                      ('one_pitch_failed',.882,.673,2.7),('all_failed',2.072,1.44,2.7)]:
            # 5 V LED strings and 12 V pitch. Reserves are engineering estimates.
            child=5*(iris+halo)+12*pitch
            other=26.25
            if label=='normal':
                # Total nominal times 1.10 is an extra sensitivity with unmodified current columns.
                cases=[('normal',49.75),('stress',54.725)]
            elif label=='all_failed':
                # Gaze +3 W, mast +4 W exhaust the remaining budget.
                cases=[('three_failed',other+child),('all_failed',other+child+7)]
            else:
                cases=[(label,other+child)]
            for case,load in cases:
                w=load/eta
                a=amps(v,.38212,w)
                rows.append([case,v,eta,iris,halo,pitch,child,load,w,a,v*a,v-.38212*a,a*a*.38212,
                             int(a<=3.24 and v*a<=71.1),int(a<=5)])
    dump(folder,'head','case E_V eta iris_A halo_A pitch_A three_children_W load_W converted_W ring_A source_W head_V loop_heat_W passes_early passes_catalog',rows)
    rows=[]
    for v,resistors,err,leak in product((24,29.4),(1,2),(.92,1.08),(0,.003,.005,.003+2*30/18500)):
        r=18*resistors*err
        delta=r*leak
        reachable=delta<.150
        t=.022*r*log((v-delta)/(.150-delta)) if reachable else 'unreachable'
        rows.append([v,resistors,err,r,leak,v/r,delta,t,.5*.022*v*v,v*v/r/resistors,.150/.01])
    dump(folder,'startup','V intact_R ratio ohm OFF_A start_A residual_V to150mV_s load_J stalled_W_each closure10mohm_A',rows)
    # Static sense windows only, no claim for dynamic safe operating area.
    rows=[]
    for name,lo,hi,dev in [('LTC4368-2',40,60,.01),('ADM1270',47,53,.015)]:
        for sh in (4.5,5.6):
            rows.append([name,sh,lo,hi,dev,lo/(sh*(1+dev)),hi/(sh*(1-dev)),hi/(12*(1-dev)),lo/(9.94*(1+dev))])
    dump(folder,'sense','device shunt_mohm low_mV high_mV shunt_fraction A_low A_high min_mohm_for_12 max_mohm_for_9_94',rows)


if __name__=='__main__':
    f=out()
    profiles(f)
    swaps(f)
    limits(f)
    plan(f)
    guards(f)
    print('EE32 and EE33 matched. EE34 is a capacity and sensitivity comparison only.')
