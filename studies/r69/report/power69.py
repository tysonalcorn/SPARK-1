# SPDX-License-Identifier: MIT
"""G67 stage times and brake coil loads. Model input energy only."""
import csv,sys,math
from pathlib import Path
def tab(n):
    with (Path(sys.argv[1])/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def near(a,b):assert abs(a-float(b))<1e-5,(a,b)
stages=tab('duty');book=tab('account')
for profile in ('reference','duty','adverse'):
    for route in ('mixed3','mixed4','survey'):
        rows=[s for s in stages if s['profile']==profile and s['route']==route]
        duration=draw=travel=starts=0
        moving=False
        for r in rows:
            dt=float(r['seconds'])
            drive=float(r['drive_input'])
            active=bool(int(r['travel']))
            new=active and not moving
            moving=active
            pulse=4*(60.6-6.7)*.14/.89 if new else 0
            aux=27.192+(39+2.16+2.8*2*.6**2+24)/.89
            hold=4*6.7/.89 if active else 5
            if profile!='reference':
                efficiency,drag,idle,thermal=(.70,1.4,4,1) if profile=='duty' else (.50,2.8,10,1.4)
                rpm=float(r['v'])/.075*30/math.pi
                torque=float(r['torque'])+drag
                current=torque/(39*.12*efficiency) if active else 0
                near(4*(idle+.6*thermal*current**2+torque*math.pi*rpm/(30*efficiency)),drive)
            near(pulse/3600,r['pickup_Wh'])
            near(aux+hold+drive,r['pack'])
            draw+=(dt*(drive+aux+hold)+pulse)/3600
            duration+=dt;travel+=dt*active;starts+=new
        case=[r for r in book if r['profile']==profile and r['route']==route and r['logic']=='24.0' and r['supply']=='trial']
        assert len(case)==3
        for r in case:
            near(1.05*draw,r['D5'])
            near(float(r['budget'])-1.05*draw,r['Dleft'])
            near(float(r['budget'])-float(r['U5']),r['Uleft'])
        m=next(r for r in case if r['environment']=='mild')
        print(profile,route,f'{duration/60:.3f} min incl {travel/60:.3f} rolling, {starts} pickups, drive {draw:.3f} Wh, mild drive margin after 5% {float(m["Dleft"]):+.3f} Wh')
        if route=='mixed3' and profile=='reference':
            print(f'Mild break-even growth {100*(float(m["budget"])/draw-1):.3f}% on this proxy only')
assert len(stages)==198

