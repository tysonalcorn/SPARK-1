"""EE35 operator-checkpoint alternatives. Offline design calculations only."""
from pathlib import Path
import sys
from study import read, emit, rail, HERE, architecture, UPPER, PILOT, COIL, APPROACH, LIFT

out=Path(sys.argv[1])
assert __debug__ and not out.resolve().is_relative_to(HERE.parents[2])
rate=(848*480*4*15+2*5000*16+20000)*1.15
export=rate*(24*210+6*180)/60e6
trips={
    # Each tuple is rooms / lift journeys / revisits. Advance on floors 1 → 2 → 3 → 1.
    'progress4':[(6,0,2),(6,1,2),(6,1,1),(6,1,1)],
    'progress5':[(5,0,2),(5,1,1),(5,0,1),(5,1,1),(4,1,1)],
    'progress6':[(4,0,1),(4,0,1),(4,1,1),(4,0,1),(4,1,1),(4,1,1)]
}
reference=[r for r in read(out/'timing.csv' if (out/'timing.csv').exists() else HERE/'timing.csv')
           if r['leg']=='delayBC30_export']
assert len(reference)==19
schedule=[]
worst=[]
ledgers=[]
for name,legs in trips.items():
    assert [sum(col) for col in zip(*legs)]==[24,3,6]
    # Additional room turnover and handling while isolated draw no energy from the disconnected pack.
    for i,(rooms,lifts,revisits) in enumerate(legs,1):
        n=2*(rooms+revisits)
        events={'corridor':rooms,'ordinary_door_contact':2*rooms,'room_scan':rooms,'verify_and_process':rooms,
                'door_wait':n,'lift_approach':lifts,'call_and_floor':2*lifts,'lift_wait_and_ride':lifts,
                'lift_exit_relocalize':lifts,'revisit_scan':revisits,'revisit_contacts':2*revisits,
                'isolated_restarts':2*(rooms+lifts+revisits),'extra_delay':0,
                'stationary_approved_export':int(i==len(legs))}
        for row in reference:
            ph=row['phase']
            if ph=='planned_retreat_to_staging':
                schedule.append([name,i,'G36_full_routes',n,APPROACH,'roll'])
                schedule.append([name,i,'entry_exit_extra',2*lifts,LIFT,'roll'])
            schedule.append([name,i,ph,events.get(ph,int(row['n'])),
                             export if row['mode']=='export' else float(row['s_each']),row['mode']])
    for base in read(out/'mass.csv'):
        if base['pack']!='N20':
            continue
        _,power=architecture('N20',float(base['kg'])+4)
        for mode,stationary,frac in [('stress',0,.25),('qualification_target',.4,.10)]:
            p=power.copy()
            for phase in ('stand','contact','roll','scrub'):
                p[phase]=rail(p[phase],42,.35)[2]
            if stationary:
                p['roll']=rail(75+9+(UPPER+PILOT+COIL)/.9,42,.35)[2]
            p['roll']=(1-frac)*p['roll']+frac*p['scrub']
            initial,seconds=[],0
            for i in range(1,len(legs)+1):
                energy=0
                for m,j,phase,count,duration,state in schedule:
                    if m!=name or j!=i:
                        continue
                    seconds+=count*duration
                    w=p[state]
                    if phase in ('room_scan','revisit_scan'):
                        w=w*(1-stationary)+p['stand']*stationary
                    energy+=count*duration*w/3600
                    if base['id']=='91':
                        ledgers.append([name,mode,i,phase,count,duration,w,energy])
                initial.append(energy)
            # A single 30 minute delay may fall on ANY leg. Full export on final leg only.
            wait=.5*p['stand']
            high=max(initial)+wait
            worst.append([name,mode,base['id'],4,len(legs),seconds/60+30,seconds/60+30+10*(len(legs)-1),
                          sum(initial)+wait,initial.index(max(initial))+1,max(initial),wait,high,576-high,
                          high/(960*.80),int(high<=576)])
emit(out,'progress','mission duty id additional_kg starts min elapsed10_min total_Wh longest_leg leg_Wh wait_Wh worst_Wh margin_Wh needed_fraction energy_only',worst)
emit(out,'progress_phases','mission duty leg phase times each_s pack_W cumulative_without_delay_Wh',ledgers)
for key in trips:
    for mode in ('stress','qualification_target'):
        rows=[r for r in worst if r[0]==key and r[1]==mode]
        assert len(rows)==48
        print(key,mode,sum(r[-1] for r in rows),round(min(r[-3] for r in rows),3),round(rows[0][6],2))
