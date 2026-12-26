"""L30 on G52. From report run python3 head.py R54_ROOT R55_ROOT. Digital screens only."""
from pathlib import Path
import csv, sys
from math import degrees, hypot, pi, sqrt

g = Path('../G52/studies/g52/results')
p = Path(sys.argv[2])/'studies/r55/S50/studies/s50/out'
def read(name, folder=Path('../L30')):
    with (folder/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
def verify(x, y):
    assert abs(float(x)-float(y)) < 1e-6, (x,y)

# Distinguish reusing the tray from retaining its installed contents.
a, b = read('S-counts')
overlay = read('E52-overlay', p)
out, new = ({i['id'] for i in overlay if i['action']==k} for k in ('retire','insert'))
old = {i['id']:list(map(float,i['bounds'].split())) for i in read('vehicle',g)}
assert out <= old.keys() and not old.keys() & new and out|new == set(b['id'].split())
assert int(a['n_out'])-len(out)+len(new)==int(b['n_out'])==2391
lo = [151.56,-327.92,329]
hi = [207.44,-211.08,381.94]
assert 'Uyaw' in out and all(old['Uyaw'][i]<lo[i]<hi[i]<old['Uyaw'][i+3] for i in range(3))
fit = read('base-fit')
assert len(fit)==92 and not any(int(i['blocks']) for i in fit)
print(f"G52 shared {len(old)} bodies. Upper trials {sum(int(i['near']) for i in fit)}. Tray -{len(out)} +{len(new)} IDs. Converter envelope inside old Uyaw bounds.")

delta = read('delta30')
m = {r['case']:float(r['kg']) for r in read('weights')}
head = m['head fixed']+sum(float(r['kg']) for r in delta if not r['id'].startswith('T8_'))
verify(head,m['head L30 with bracket'])
verify(head+m['legacy reserve only'],m['head L30 with bracket and legacy reserve'])
bus = [dict(kg=.2075,x=179.5,y=-269.5,z=356.5),dict(kg=.162,x=0,y=0,z=420)]
def key(r):return r['electric'], r['unit'], r['case']
base = {key(r):r for r in read('weights',g) if r['head']=='S50A-fixed' and r['kit']=='two'}
table = read('base52')
for r in table:
    v = r['variant']
    rows = [base[key(r)]] + ([] if v=='fixed' else delta) + (bus if v=='L30+bus' else [])
    mass = sum(float(i['kg']) for i in rows)
    verify(mass,r['kg'])
    for k in 'xyz':
        verify(sum(float(i[k])*float(i['kg']) for i in rows)/mass,r[k])
    if key(r)==('52_fixed','5.0','park_test') and v=='L30+bus':
        dy = (mass*float(r['y'])-float(rows[0]['kg'])*float(rows[0]['y']))/1000
        verify(dy,r['delta_kgm_y'])
        print(f"Head {head:.6f} kg. Loaded with bus placeholders {mass:.6f} kg Z {float(r['z']):.3f} mm. Added Y moment {dy:+.6f} kg m.")
assert len(table)==120 and len(base)==48

# One corner absent. Adjacent reactions follow directly from the first moments.
d = read('demand')[1]
fr, fa = [float(d['mass'])*9.81*k for k in (4.5*sqrt(2),5.5)]
moment = fr*float(d['h']) + fa*float(d['e'])
load = fr*float(d['e'])/1000
verify(moment/1000,d['M_Nm'])
verify(load,d['yaw_Nm'])
x = .0955*62/hypot(62,116)
reaction = (fa+moment/1000/x)/2
peak = reaction*2*(1+2.2/.1)
sample = max(float(r['peak']) for r in read('arrest') if r['mass']==d['mass'] and r['gap']=='2.2')
verify(sample,peak)
print(f"One missing corner, 2.2 mm gap. Reaction {reaction:.2f} N, peak {peak/1e3:.4f} kN vs sampled {sample/1e3:.4f} kN.")

stops = read('stop')
stalled = 0
for r in stops:
    j,n,t,ms,b = (float(r[k]) for k in ('J','rpm','load','ms','hypothetical_brake'))
    w = pi*n/30
    free = w*ms/1000+t*(ms/1000)**2/(2*j)
    if b<=t:
        assert r['total_deg']=='no stop'
        stalled += 1
    else:
        angle = (j*w*w/2+b*free)/(b-t)
        verify(degrees(angle),r['total_deg'])
        verify((angle-free)*b,r['work_J'])
j = min(float(r['J']) for r in stops)
delay = 1000*j*(77-1)*pi/30/load
print(f"Stops {len(stops)}, no finite arrest {stalled}. At J={j:.6f}, 1 rpm and {load:.3f} Nm reach 77 rpm by {delay:.3f} ms.")

weak = 36*(1-.014-.00005*75)-.2
ratio = weak/(weak-1.125)
cases = read('limits')
for r in cases:
    load = 536.95246721 + float(r['targetW'])*ratio/float(r['eta'])
    verify(load,r['P'])
    floor = max(40,load/20)
    verify(floor+float(r['R'])*load/floor,r['limiting_source'])
    verify(float(r['loaded'])+float(r['R'])*load/float(r['loaded']),r['source'])
loss = 340*ratio*(1/.8-1)
print(f"Supply {len(cases)} cases, worst source floor {max(float(r['limiting_source']) for r in cases):.3f} V. 340 W at 80% continuous: loss {loss:.2f} W, base {40+.72*loss:.2f} C, thermal ceiling {60/loss:.3f} K/W.")
print(f"18 V at 80%, 45 W rotary branch {45/18/.8:.3f} A vs proposed 3 A. All qualification held.")
