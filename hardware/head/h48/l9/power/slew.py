"""Bound forward slew for the optional stationary current guard. No controller or test IO."""
from math import sqrt
from itertools import product
import csv
from pathlib import Path
D=Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Keep assertions enabled')


def write(name,data):
    with (D/name).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(data)


def draw(v,r,p):
    return 2*p/(v+sqrt(v*v-4*r*p))


# Worst threshold from the comparator overdrive study. Qualification ceiling, not a rating.
threshold=4.22843
pulse=[]
for volts,n,L,t in product([23,29.4,32,36],[4,3,2],[70,45],[1,3,4,5,8]):
    # Lossless bound applies to all forward paths only if the entire current goes through the chokes.
    peak=threshold+volts*t/(n*L)
    pulse.append(dict(across_bank_V=volts,active=n,minimum_uH_each=L,total_delay_us=t,
                      upper_A=round(peak,6),under5=int(peak<5),max_delay_us=round((5-threshold)*n*L/volts,6)))
write('forward.csv',pulse)
targets=[p['upper_A'] for p in pulse if p['active']>=3 and p['minimum_uH_each']==70 and p['total_delay_us']<=4]
assert max(targets)<5 and max(r['upper_A']for r in pulse)>5
print('conditional bound',len(targets),max(targets))
rows=[]
for volts,n,r_k,watts,eff in product([23.,24.,29.4],[1,2],[.0155,.025],[36.30,49.75,54.725,83.21],[.85,.90]):
    r=.15+n*(.053+.00306+.010)+4*r_k
    current=draw(volts,r,watts/eff)
    rows.append(dict(bus_V=volts,stages=n,coil_ohm=r_k,load_W=watts,eta=eff,current_A=round(current,6),
                     bus_W=round(volts*current,6),coil_W=round(current*current*4*r_k,6),
                     terminal_V=round(volts-r*current,6),below_earliest=int(current<3.24 and volts*current<71.1)))
write('burden.csv',rows)
safe=[p for p in rows if p['load_W']==54.725]
print('stress maxima',*[max(p[k]for p in safe)for k in ['current_A','bus_W','coil_W']])
assert all(p['below_earliest']for p in safe)
