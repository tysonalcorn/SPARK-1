"""Independent B36 sensitivity. Pass L36 root. A/B are alternate heads. No drive operation."""
from pathlib import Path
from csv import DictReader
import math,sys
p=Path(sys.argv[1])
def table(k):return list(DictReader((p/(k+'.csv')).open()))
for r in table('Bvehicle36'):
    a=next(q for q in table('vehicle36')if(q['wd'],q['pose'],q['host'],q['head'])==(r['wd'],r['pose'],r['host'],'A36_link'))
    assert abs(float(a['kg'])-.001225368+.000640-float(r['kg']))<1.e-7
print('B36 common fastener mass substitution, g',round((-0.001225368+.000640)*1000,6),'vehicle rows',len(table('Bvehicle36')))
w0=math.pi/60
limit=math.pi/18
q=[r for r in table('Bgaze36')if float(r['share'])==.5]
for r in q:
    assert abs(math.hypot(float(r['x']),float(r['y']))*float(r['kg'])-float(r['moment']))<1.e-9
J=min(float(r['J'])for r in q)
for r in table('Bstop36'):
    dm,R,tol=(.25,170,1)if r['case']=='challenge' else(.05,120,.5)
    moment=max(float(a['moment'])for a in q)+dm*R+(float(q[0]['kg'])+dm)*tol+1.1152
    A=float(r['cap'])+moment*math.hypot(4.5,4.5)*9.81/1000
    assert abs(moment-float(r['moment']))<1e-6
    def required(delay):
        v=w0+A*delay/J
        remain=limit-delay*(w0+v)/2
        return A+J*v*v/2/remain if remain>0 else math.inf
    assert abs(required(.03)-float(r['required30']))<1e-6
    lo,hi=0.,.2
    for _ in range(52):
        mid=(lo+hi)/2
        if required(mid)<=6:lo=mid
        else:hi=mid
    assert abs(lo*1000-float(r['ideal6_max_ms']or 0))<1e-5
    print(r['case'],r['cap'],'Nm motor residual, minimum ideal output Nm at 30ms',round(required(.03),3),'latest 6Nm step ms',round(lo*1000,3)if lo else 'impossible')
# L35 pulse source in pinned R59. 41.40565109 V open, lumped 86.25 milliohms. Keep separate from charge-varying route.
for w in (574.18638925,673.15931175):
    V=(41.40565109+math.sqrt(41.40565109**2-4*.08625*w))*.5
    print('bus W',w,'weak loaded V',round(V,4),'open V needed at 40.5 guard',round(40.5+.08625*w/40.5,4))

