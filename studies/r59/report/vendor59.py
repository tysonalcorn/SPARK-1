"""R59 offline EE56 current screen. No hardware control or release."""
from pathlib import Path
import csv, math, sys
def rows(name):
    with (Path(sys.argv[1]) / (name+'.csv')).open() as f:
        return list(csv.DictReader(f))
a=rows("s53_calc")
b=rows("brake24")
assert len(a)==884 and len(b)==32
I=[]
for r in a:
    d=max(abs(float(r[k])) for k in ['LF','RF','LB','RB'])
    assert int(r['feasible']) and abs(d-float(r['peakA']))<1e-7
    I.append(d)
k=.167*7360/247
print('Motor rpm %.3f, nominal torque efficiency %.5f, torque at 65 pct %.4f Nm'%(.06/.07*30/math.pi*7360/247,34/(7.6*k),7.6*k*.65))
e=.093*40/math.sqrt(2)
print('Conditional error %.6f Arms assuming 40 A peak full scale and sinusoidal conversion'%e)
for eta in [.65,.50]:
    demand=[i*.65/eta for i in I]
    print('eta %.2f demand %.6f Arms, allowed error %.6f Arms, empty intervals %d/%d'%(eta,max(demand),(7.6-max(demand))/2,sum(i+2*e>7.6 for i in demand),len(I)))
r=max(b,key=lambda t:float(t['current_each']))
i=float(r['release_each_W'])/float(r['V'])
assert abs(i-float(r['current_each']))<1e-6
print('Cold coil %.5f A vs OUT0 PNP 1.5 A, supply margin %.3f W'%(i,200-float(r['D24_total'])))
print('Wheel brake equivalent %.2f N vs assumed equal support grip %.2f N'%(90/.07,.60*110*9.81/4))
print('No release. No dynamic, transient or independent restraint credit.')
