# SPDX-License-Identifier: MIT
"""Independent lower bounds and paired-phase accounting. No motion commands."""
import csv,sys,math
from decimal import Decimal as D
from collections import defaultdict
from pathlib import Path
p,q=map(Path,sys.argv[1:])
def rows(k,d=p):
    with (d/(k+'.csv')).open()as f:r=list(csv.DictReader(f))
    assert all(t['release']=='0'for t in r)
    return r
def close(a,b):assert abs(a-b)<2e-6,(a,b)
g=9.80665
edge=rows('edge')
assert len(edge)==8844
# Preserve adjacent phase pairs, including both signs concealed by zero nominal rise.
sets=defaultdict(list)
for a,b in zip(edge[::2],edge[1::2]):
    assert (a['phase'],b['phase'])==('0','1')
    assert all(a[k]==b[k]for k in 'case kg x y z radius site direction rise grade left right mode missing'.split())
    key=a['case'],a['site'],'split' if a['left']!=a['right']else 'even',a['mode']
    sets[key].append(max(float(j['Nm'])for j in (a,b))if a['feasible']==b['feasible']=='1'else math.inf)
for t in rows('tier'):
    key=tuple(t[k]for k in ('case','site','surface','op'))
    v=sets[key]
    assert len(v)==int(t['runs']) and sum(map(math.isfinite,v))==int(t['possible'])
    for k,w in [('5p5',5.5),('12',12),('16',16),('24',24)]:
        assert sum(x<=w for x in v)==int(t['all_with_'+k])
    if key[:2]==('heavy','reference'):
        print(key[2],key[3],'possible, <=5.5, <=24, total:',t['possible'],t['all_with_5p5'],t['all_with_24'],len(v))
assert len(sets)==130
# In a static uphill hold, resolve leading-axle forces against the corner.
# X=+176,-198 relative to axle datum. Sum normals and moments about the rear contact.
# Front horizontal reaction Hf=(Tf-s*Vf)/c. Rear reaction Tt=H-Hf.
# (374+R*s/c)*Vf = W*(x+198)-z*H+h*Tf/c.
# Then Tt+k*Tf=B. With Nf,Nt live brakes, max demand >= 1.5*R*B/(Nt+k*Nf).
for r in edge:
    if (r['case'],r['site'],r['phase'],r['direction'],r['grade'],r['rise'],r['left'],r['right'])!=('heavy','reference','0','1','0.02','6.35','0.6','0.6'):continue
    if r['mode']not in ('hold_3','hold_4'):continue
    m,x,z,R,h=map(float,[r[k]for k in ('kg','x','z','radius','rise')]);W=m*g/math.hypot(1,.02);H=.02*W
    gap=31.75
    c=math.sqrt(R*R/(gap*gap+h*h)-.25)*gap/R-h/(2*R)
    s=math.sqrt(1-c*c)
    L=374+R*s/c
    B=H+s*((x+198)*W-z*H)/(c*L)
    k=1/c-h*s/(L*c*c)
    lost=r['missing'][-1]
    need=.0015*R*B/((2-(lost=='B'))+k*(2-(lost=='F')))
    assert need>5.5 and (r['feasible']=='0'or float(r['Nm'])>=need-1e-5)
    print('missing',r['missing'],'necessary Nm ignoring side balance',round(need,4),'tabulated with sides',r['Nm']or 'infeasible')
for a in rows('runout'):
    v,t,d=map(float,[a[k]for k in ('v0','delay_s','g')])
    r=(v*t+.01*g*t*t+(v+.02*g*t)**2/(2*d*g))*1000
    close(r,float(a['total_mm']))
    if d==.02 and t in (.047,.25):print('conditional runout mm',v,t,round(r,3))
for k in sorted(set(r['gauge']for r in rows('barrel'))):
    s=[r for r in rows('barrel')if r['gauge']==k]
    x=45-float(s[0]['OD'])/2;y=24.7-float(s[0]['length'])
    close(x,float(s[0]['radial_room']));close(y,float(s[0]['axial_room']))
    print(k,'radial, axial mm',round(x,3),round(y,3),'positive barrel hits',sum(int(z['barrel_hit'])for z in s))
cost=rows('ledger',q)
for k in ('low','high'):
    t=next(a for a in rows('accounts')if a['scenario']=='Kinco'and a['level']==k)
    b=[r for r in cost if r['arch']=='B44'and r['cc']=='USD'and r[k]not in ('TBD','open','')]
    v=sum(D(r[k])for r in b if r['key'].startswith('G66/'))
    assert D(t['add_four'])==D(t['remove_CNY'])==9116 and D(t['remove_USD'])==v
    assert sum(D(r[k])for r in b)-v==D(t['partial_USD'])
    print(k,'Kinco apparent USD reduction = retired station scope',v)

