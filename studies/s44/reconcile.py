# SPDX-License-Identifier: MIT
"""S44 readback and substitution. Nominal working weights only. No release."""
import csv,hashlib,io,math,zipfile
from pathlib import Path
def rows(n):
    return list(csv.DictReader(open(n+'.csv')))
def keys(n):
    t=rows(n);d={r['id']:r for r in t};assert len(t)==len(d)
    return d
def emit(name,t):
    with open('results/'+name+'.csv','w')as f:
        w=csv.DictWriter(f,list(t[0]),lineterminator='\n')
        w.writeheader();w.writerows(t)
D=keys('masswork/installed44')
A=keys('results/added')
B=keys('results/N40-substitute')
I=keys('results/S44-body-index')
assert len(A)==65 and len(I)==1975 and len(B)==27
assert set(I)==set(keys('results/finish'))==set(D)&set(I)
assert len(D)==len(I)+1
with zipfile.ZipFile('results/N40-alternate.zip')as z:
    keep=set(z.read('order.txt').decode().splitlines())
    assert len(keep)==44
old={k:v for k,v in A.items() if v['lot'] in ['cassette','keeper','protected volume'] and k not in keep}
assert len(old)==23
removed={k:(float(D[k]['mid_g'])/1000,*[float(D[k][x])for x in 'xyz'])for k in old}
new={}
for k,r in B.items():
    b=list(map(float,r['bounds'].split()))
    # All substitute solids are single rectangular gauges.
    assert abs(math.prod(b[i+3]-b[i]for i in range(3))-float(r['volume']))<.01
    new[k]=(float(r['g'])/1000,*[(b[i]+b[i+3])/2 for i in range(3)])
def combine(d):return [sum(r[0]for r in d.values())]+[sum(r[0]*r[i]for r in d.values())for i in range(1,4)]
sub,add=combine(removed),combine(new)
assert len(I)-len(removed)+len(new)==1979
emit('N40-crosswalk',[dict(id=k,action=x,kg=v[0],x=v[1],y=v[2],z=v[3],release=0)for x,d in [('remove',removed),('add',new)]for k,v in d.items()])
print('remove',sub[0],'add',add[0])
t=[]
for r in rows('masswork/load44'):
    if r['scenario']!='mid':continue
    w=float(r['kg']);n=w+add[0]-sub[0]
    xy=[(w*float(r[c+'_mm'])+add[i]-sub[i])/n for i,c in enumerate('xyz',1)]
    h=r['reference']=='Hermes_arithmetic'
    t.append(dict(case=r['reference'],pose=r['pose'],growth=r['growth'],kg=n,x=xy[0],y=xy[1],z=xy[2],payload_kg=n-60 if h else '',excess_kg=n-110 if h else '',above300_kgm=(xy[2]-300)*n/1000 if h else '',release=0))
    if r['growth']=='1' and r['pose']=='extended_half':
        print(r['reference'],round(n,4),round(xy[2],4))
emit('N40-moments',t)
assert len(t)==18
assert len(rows('results/installed'))==173
assert len(rows('results/access'))==66
assert len(rows('results/access-pairs'))==506
assert len(rows('results/N40-tests'))==114
assert sum(int(x['clashes'])for x in rows('results/N40-tests')if x['test'] in ('seat','forward continuous','sloped receiver straight'))==0
assert sum(int(x['blocked'])for x in rows('results/access')if x['case'].startswith('Roll'))==5
assert len(rows('table/checks'))==114
assert len(rows('slice/plates'))==4
assert hashlib.sha256(Path('model.py').read_bytes()).hexdigest()=='d11f8dbee9f59a50c4d3f37097820bd0d87406d296ae66b315c7e488ea1cad23'
print('Nominal records reconciled. All hardware gates remain open.')
