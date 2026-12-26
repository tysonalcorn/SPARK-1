"""Compare provisional mechanical data exactly as received, without selecting any drive."""
from pathlib import Path
import csv,sys,hashlib
p,d=map(Path,sys.argv[1:]); d.mkdir(exist_ok=True,parents=True)
def read(k,h):
    f=p/(k+'.csv')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==h
    return list(csv.DictReader(f.open()))
a=read('compare','819b156c0dee6c8308f473ada9a9bbf100c0513979fae5a6a31406b5e95443a3')
t=read('traction','d5899821002c73fc225dc6db3fd8ba9e3785bb7fecfc26878c058c672c351423')
s=read('stop-demand','5bbfcf7a29c5f08ba892c7cd7e25027f26e619c135e2e90458083f689f3679b9')
assert (len(a),len(t),len(s))==(40,1152,2304)
for r in a:
    assert abs(float(r['m'])+float(r['upper'])+float(r['pack_sensitivity'])-float(r['loaded']))<.000001
    assert abs(float(r['loaded'])+float(r['margin_to_110'])-110)<.000001
for q in t:
    mass=float(q['total_kg']); f=mass*(.30+9.80665*float(q['drag']))
    assert abs(float(q['wheel_power_W'])-.06*f)<.000001
    assert abs(.075*.5*f*(1+float(q['Y'])/.2645)-float(q['wheel_Nm']))<1e-6
for q in s:
    assert abs(.5*float(q['total_kg'])*float(q['peak'])**2-float(q['energy_J']))<1e-5
with (d/'g42.csv').open('w',newline='')as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('upper_including_everything_kg total_kg traction_cases accepted_math max_pair_output_W max_wheel_Nm max_load_motor_Nm min_ratio stop_cases max_stop_m max_energy_J release'.split())
    for m in (20,40,55,70):
        tr=[r for r in t if float(r['upper_kg'])==m]
        st=[r for r in s if float(r['upper_kg'])==m and float(r['speed'])==.06]
        w.writerow([m,m+70,len(tr),sum(int(r['screen'])for r in tr),*[max(float(r[k])for r in tr)for k in ('wheel_power_W','wheel_Nm','motor_load_Nm')],
             min(float(r['ratio'])for r in tr),len(st),max(float(r['stop'])for r in st),max(float(r['energy_J'])for r in st),0])
