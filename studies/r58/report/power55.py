# SPDX-License-Identifier: MIT
"""R58. Independent numerical screens using EE55 tables, Python 3. No hardware I/O."""
import csv
import math
import sys
from pathlib import Path

base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "EE55/hardware/electrical/ee55"
def read(stem):
    with (base / "tables" / (stem + ".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f))

phases, missions, sweep = map(read, ("phases", "mission", "efficiency"))
# EE55 circuits.py cold chart proxy. Loaded chart plus separate stress overlay.
curve = [(0,53),(1,51.6),(5,50.5),(10,48.35),(15,46.4),(18,45.1),(20,44.4),
         (25,42.3),(27,40.6),(29.281,37)]
R = .08625
def src(ah):
    x = ah / .75
    for (a,v), (b,w) in zip(curve,curve[1:]):
        if a <= x <= b:
            return v + (w-v)*(x-a)/(b-a) - 2.2
    raise ValueError(ah)

def bus(q, watts, fixed_A=0):
    v = src(q) - R * fixed_A
    return (v + math.sqrt(v*v - 4*R*watts))/2

u_peak = 255.08412885 + 2.1 + (242 * 39.2/38.075) * (828/700)
d_peak = 493.75 + 32.1 + 147.44/.82
for name,p,i in [('U', u_peak,1.355), ('D high',d_peak,0)]:
    need = 40.5 + R * (p/40.5+i)
    v = 41.40565109 - R*i
    print(f'{name} needs {need:.4f} V equivalent source for 40.5 V guard. At 41.40565 V source, loaded {(v+math.sqrt(v*v-4*R*p))/2:.4f} V')

# All scenarios below are cold stress. Reconstruct auxiliary output by removing
# the direct D allowances, drive power and 82% input loss. Keep 2.16 W cooling.
def run(task, rail='D', eta=.82, extra=0):
    opt, route, n, leg = task
    high = opt == 'adverse'
    bias = 12 + 6 + 2.1 + 12*high
    tail = 1.355 if rail=='U' else 0
    peak = u_peak if rail=='U' else bias + (493.75 if high else 395) + ((147.44 if high else 137.44)+extra)/eta
    q = elapsed = 0
    guard_loss = None
    for r in phases:
        if (r['option'],r['route'],int(r['n']),int(r['j'])) != task or r['mode']!='stress':
            continue
        w = float(r['U_W'])
        if rail=='D':
            direct = bias + float(r['drive'])
            w = direct + ((float(r['D_W']) - direct)*.82 + extra)/eta
        s = float(r['duration_s'])
        steps = math.ceil(s/5)
        for _ in range(steps):
            v = bus(q,w)
            assert v >= 39.2 and w/v <= 40
            q += (s/steps)/3600 * w/v
            elapsed += s/steps/60
            if guard_loss is None and bus(q,peak,tail)<40.5:
                guard_loss = elapsed
    if task==('adverse','survey',3,2) and rail=='D':
        assert abs(guard_loss - 160.34362222)<1e-5
        print(f'  D guard lost with {elapsed-guard_loss:.4f} min remaining')
    assert q > 0
    # Declining source and constant peak make the endpoint the worst guard.
    return q, bus(q,peak,tail)

def inside(res):
    q,v = res
    return q <= 15.6 and v >= 40.5

def boundary(lo,hi,test):
    assert test(lo) != test(hi)
    for _ in range(30):
        mid=(lo+hi)/2
        if test(mid):
            lo=mid
        else:
            hi=mid
    return (lo+hi)/2

mixed = ('adverse','mixed3',1,1)
last = ('adverse','desk',4,3)
for t in [('quad','mixed3',1,1), mixed, ('adverse','survey',3,2), last]:
    m, = [r for r in missions if (r['option'],r['route'],int(r['n']),int(r['j']))==t and r['mode']=='stress' and r['env']=='cold']
    print(*t, 'envelope_only',m['envelope_only'],'guard loss min',m['guard405_first'] or '-')
    for rail in 'UD':
        q,v=run(t,rail)
        assert abs(q-float(m[rail+'Ah'])) < 1e-6
        print(f'  {rail} {q:.4f} Ah, endpoint peak {v:.4f} V')
for t in (mixed,last):
    for e in (.82,.88,.90):
        check, = [r for r in sweep if r['path']==t[0] and r['route']==t[1] and int(r['leg'])==t[3] and float(r['eta'])==e]
        q,v=run(t,eta=e)
        assert max(abs(q-float(check['D_Ah'])),abs(v-float(check['Vguard']))) < 1e-6
        print(f'{t[1]} {t[3]} D at {100*e:.0f}% = {q:.4f} Ah, {v:.4f} V')
    minimum=boundary(.82,.95,lambda e:not inside(run(t,eta=e)))
    print(f'  Minimum uniform D auxiliary efficiency {100*minimum:.3f}%')
limit=boundary(0,7,lambda w:inside(run(mixed,eta=.88,extra=w)))
q,v=run(mixed,eta=.88,extra=limit)
print(f'Adverse 3h, D at 88%, additional 24 V continuous output limit {limit:.3f} W ({limit/24:.3f} A), {q:.4f} Ah, {v:.4f} V')
thermal_load=147.44+limit
print(f'At limit and sustained peak 24 V load, maximum thermal resistance at 45 C with 95 C target {50/(thermal_load*(1/.88-1)):.3f} K/W')
print(f'At 147.44 W and 6.1 K/W free convection, minimum efficiency for 95 C case at 45 C ambient {100*147.44/(147.44+50/6.1):.3f}%')
