"""Reconcile two local studies on a shared timing and power basis."""
import csv,sys,hashlib
from pathlib import Path
from math import sqrt
root,s36,out=map(Path,sys.argv[1:])
assert __debug__
out.mkdir(exist_ok=False)
def read(f,d=None):
    if d:assert hashlib.sha256(f.read_bytes()).hexdigest()==d
    return list(csv.DictReader(f.open()))
ref=read(s36/'energy.csv','d304bf47c06fd97ea5486fdc7ea925d487c8a81644971acf248b17098e4af629')
mass=read(s36/'mass.csv','cc2e643612454d88ab0a45fad5a32fabafbcc3d51fc1ce043adf37c032eceeb9')
baseline=read(s36/'mission.csv','e241df247be43a97a1fe9affc59de4342fdf248b1952764b3c36322aacf6cc09')
power=read(root/'loads.csv')
ee=read(root/'mission.csv')
assert max(abs(float(r['y_mm'])) for r in mass)<50
assert all(r['real_wheels_restraints_kg']=='TBD'for r in mass)
with (out/'bridge.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('profile delayed minutes S36_Wh plus_sensor_service_Wh shared_110kg_sill_Wh EE36_Wh shared_margin_Wh release'.split())
    for entry in ref:
        profile=entry['profile']
        late=entry['delayed']
        mode={'target':'full','slow restart':'long_grants','high duty':'envelope'}[profile]
        high=profile=='high duty'
        lo=next(r for r in power if r['id']=='N40' and r['demand']==('envelope' if high else 'efficient'))
        adj=(float(lo['idle24_W'])-(132.058824 if high else 70.647059))/.9
        cases=[r for r in baseline if r['profile']==profile and r['delayed']==late]
        match=next(r for r in ee if r['id']=='N40' and r['OCV']=='42' and r['route']==mode and r['mission']==('delayed' if late=='1' else 'regular'))
        t=sum(float(r['seconds']) for r in cases)
        assert abs(t/60-float(match['elapsed_min']))<.001
        def calc(include,lip):
            val=0
            for r in cases:
                P=float(r['regulated_W'])
                if include and r['load'] in ('roll','turn','lip','arm','wait','camera'):P+=adj
                if lip and r['load']=='lip':P=float(lo['lip_W'])
                I=2*P/(42+sqrt(42**2-4*.35*P))
                val+=42*I*float(r['seconds'])/3600
            return val
        a,b,c=calc(False,False),calc(True,False),calc(True,True)
        assert abs(a-float(entry['Wh']))<.0001 and abs(c-float(match['all_Wh']))<.0001
        w.writerow([profile,late,round(t/60,6),round(a,6),round(b-a,6),round(b,6),round(c,6),round(1152-b,6),0])
