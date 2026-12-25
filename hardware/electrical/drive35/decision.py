"""Independent arithmetic checks and EE35 decision thresholds. Digital only."""
import csv
from itertools import product
from pathlib import Path
import sys
from study import read, emit, rail, HERE, UPPER, PILOT, COIL

root=Path(sys.argv[1])
assert __debug__ and not root.resolve().is_relative_to(HERE.parents[2])
rows=read(root/'routes.csv')
decisions=[]
for pack,mission,addition,ocv,fraction in sorted(set(tuple(r[k] for k in
        ('pack','mission','addition','OCV_V','high_frac')) for r in rows)):
    group=[r for r in rows if (r['pack'],r['mission'],r['addition'],r['OCV_V'],r['high_frac'])==
           (pack,mission,addition,ocv,fraction)]
    assert len(group)==48
    worst=max(group,key=lambda r:float(r['worst_start_Wh']))
    decisions.append([pack,mission,addition,ocv,fraction,worst['id'],worst['elapsed10_min'],
                     worst['worst_start_Wh'],worst['margin_Wh'],worst['min_use'],
                     sum(int(r['energy_only']) for r in group)])
emit(root,'decision','pack mission addition OCV_V scrub_fraction worst_case elapsed10_min max_Wh min_margin_Wh needed_fraction energy_only_of48',decisions)
# Invert the hard per-start dispatch cap. Never combine leftover capacities.
probe=[]
records=read(root/'route_example.csv')
for m,j in sorted(set((r['mission'],r['leg_n']) for r in records)):
    rows=[r for r in records if (r['mission'],r['leg_n'])==(m,j)]
    work=[r for r in rows if r['phase'] in {'corridor','room_scan','revisit_scan','lift_approach',
           'lift_exit_relocalize','planned_retreat_to_staging','G36_added_circulation'}]
    def time(r):
        return float(r['s_each'])*float(r['count'])/3600
    def wh(r):
        return time(r)*float(r['pack_W'])
    assert abs(sum(map(wh,rows))-float(rows[-1]['accumulated_Wh']))<.001
    # Any stationary scan time must satisfy coverage and sensor stop constraints.
    for stationary in (0,.4):
        hold=stationary*sum(time(r) for r in work if 'scan' in r['phase'])
        other=sum(wh(r) for r in rows if r not in work)+hold*rail((UPPER+6)/.9,42,.35)[2]
        rolling=sum(map(time,work))-hold
        cap=(576-other)/rolling
        d=cap*(1-.35*cap/42**2)-(UPPER+PILOT+COIL)/.90-9
        # Qualification target: 75 W level for 90% and 150 W scrub for 10%.
        test=other+rolling*sum(f*rail(w+9+(UPPER+PILOT+COIL)/.9,42,.35)[2] for f,w in [(.9,75),(.1,150)])
        probe.append([m,j,rows[0]['timing'],stationary,other,rolling,cap,d,test,576-test,int(test<=576)])
emit(root,'targets','mission j leg stationary_scan_fraction other_Wh rolling_h cap_roll_pack_W equivalent_max_drive_W target_Wh margin_Wh energy_only',probe)
# Compare algebraic branch power with source including line loss and regulator heat.
for r in read(root/'bus.csv'):
    i=float(r['pack_A'])
    v=float(r['Vload'])
    p=float(r['bus_W'])
    assert abs(i*v-p)<1e-4
    assert abs(float(r['pack_W'])-p-i*i*float(r['loop_ohm']))<1e-4
    assert r['command']!='fault' or r['normal_screen']=='0'
# G36 nominally keeps a low travel path. The standard 720 Wh pocket remains a hard reject.
for row in read(root/'gauges.csv'):
    if row['stage']=='old_pocket':
        assert int(row['clashes'])>0
    if row['stage']=='new_sweep':
        assert int(row['clashes'])==0 and int(row['comparisons'])==2008
for r in read(root/'summary.csv'):
    assert float(r['min_margin_Wh'])<=float(r['max_margin_Wh'])
    expected=float(r['worst_min_usable'])*(.8*(960 if r['pack']=='N20' else 720))
    assert abs(expected+float(r['min_margin_Wh'])-(576 if r['pack']=='N20' else 432))<.001
# Static output requirements only. Two independently interrupted series paths plus direct STO.
faults=[]
for k,trip,weld,stuck,pre,rotor,arm in product(('off','drive','arm'),(0,1),(0,1,2),
                                               (0,1,2),(0,1),(0,1),(0,1)):
    # rotor indicates a released-on-fault brake, arm a failed-to-hold gravity axis.
    # pre represents a welded precharge contact downstream of K1/K2.
    clean=(not trip and not pre and not rotor and not arm)
    drive=k=='drive' and clean
    manip=k=='arm' and clean
    k1=drive or manip or weld==1
    k2=drive or manip or weld==2
    sto1=drive or stuck==1
    sto2=drive or stuck==2
    source=k1 and k2
    motor=source and sto1 and sto2
    if trip:
        assert not motor and not source
    if motor:
        assert not manip
    faults.append([k,trip,weld,stuck,pre,rotor,arm,int(source),int(motor),int(manip),
                   int(not (rotor or arm) and trip)])
emit(root,'requests','request stop welded_master stuck_STO_bad welded_precharge lost_wheel_brake lost_arm_hold common_supply electrical_drive_enable arm_request stop_with_no_restraint_fault',faults)
print('Reconciled',len(decisions),'route groups and',len(faults),'static requirements')
