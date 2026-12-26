"""R55 independent matched mass and level failure comparisons. Run from report."""
import csv
from pathlib import Path
from math import fsum, sqrt, hypot
S=Path('../S50/studies/s50/out')
G=Path('../G51/studies/g51')
from reference import resolve
def read(p):
    with resolve(p).open() as f: return list(csv.DictReader(f))
def vector(rows,sgn=1):
    return [sgn*fsum(float(r['kg'])*(float(r[k]) if k else 1) for r in rows) for k in ('','x','y','z')]
def combine(*terms):
    return [fsum(col) for col in zip(*terms)]
def values(v):
    return [v[0]]+[i/v[0] for i in v[1:]]
def display(name,v):
    print(name,*(round(x,6) for x in values(v)))
A=read(S/'mass-items.csv')
keep=[r for r in read(G/'basis/passive_mass.csv') if r['id'].endswith(('root','washer'))]
assert len(A)==56 and len(keep)==16
pair=combine(vector(A+keep),vector(read(G/'results/axle_mass.csv'),-1))
print('S50 mass rows, reused rows, G51 rear substitution kg',len(A),len(keep),round(pair[0],6))
B={(r['branch'],r['unit'],r['case']):vector([r]) for r in read(G/'results/mass.csv')}
T=read(Path('../EE52/hardware/electrical/ee52/tables/signed.csv'))
fixed=[r for r in T if r['variant']=='fixed']
actions={(r['action'],r['id']) for r in read(S/'E52-overlay.csv')}
expected={('retire' if float(r['kg'])<0 else 'insert',r['name'].removeprefix('relief ')) for r in fixed}
assert actions==expected|{('insert','U_aft_lid52')}
lost,added=[sum(a==op for a,b in actions) for op in ('retire','insert')]
assert (lost,added)==(26,13)
print('EE52 fixed retire, insert, net bodies from 2345',lost,added,2345-lost+added)
L=vector(read(Path('../L29/increment.csv')))
e={k:vector([r for r in T if r['variant']==k]) for k in ('fixed','future')}
cases=read(S/'E52-mass.csv')
assert len(cases)==48
for r in cases:
    k=r['branch']
    b=B['stationary' if k=='fixed' else 'yaw comparison',r['unit'],r['case']]
    actual=combine(b,pair,e[k])
    assert all(abs(x-float(r[key]))<1e-6 for key,x in zip(('kg','x','y','z'),values(actual)))
    assert r['release']=='0'
print('Verified S50 EE52 mass and CG rows',len(cases))
base=combine(B['stationary','5.0','park_test'],pair)
yaw=combine(B['yaw comparison','5.0','park_test'],pair)
print('Cases with two assumed 5 kg drives and 500 g object. kg and xyz mm')
display('S50-A fixed before overlay',base)
display('S50-A L29 no EE52 substitution',combine(base,L))
print('Electrical shift fixed, future, difference kg',*(round(f,6) for f in (e['fixed'][0],e['future'][0],e['future'][0]-e['fixed'][0])))
for title,v in [('S50 EE52 fixed',combine(base,e['fixed'])),('S50 EE52 future L28',combine(yaw,e['future'])),('S50 EE52 future L29 sensitivity only',combine(base,L,e['future']))]:
    display(title,v)
    m,x,y,z=values(v)
    # Level, trailing wheels aligned. Remaining diagonal from aft-right to front-left.
    span=176+202+29.36875
    fraction=(x+202+29.36875)/span
    edge=(span*(y+197)-433*(x+202+29.36875))/hypot(span,433)
    leg=sqrt(38.1**2-(31.75/2)**2)-6.35
    need=((1-fraction)*sqrt((38.1/leg)**2-1)+.07)/fraction
    print('  front-right loss signed margin mm, rear grip raw / factored',round(edge,4),round(need,4),round(1.5*need,4))
