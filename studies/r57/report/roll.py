"""R57 • signed reconciliation. Pass public R54 root, public R56 root and optionally S52/studies/s52 and L32."""
import sys,csv
from pathlib import Path
from decimal import Decimal
from collections import Counter
from math import fsum
r54=Path(sys.argv[1])/'studies/r54'
r56=Path(sys.argv[2])/'studies/r56'
s=Path(sys.argv[3]) if len(sys.argv)>3 else Path('../S52/studies/s52')
l=Path(sys.argv[4]) if len(sys.argv)>4 else Path('../L32')
e=Path('../EE54/hardware/electrical/ee54/tables')
def read(p,k):
 with (p/(k+'.csv')).open() as f:return list(csv.DictReader(f))
def get(rows,**kw):return next(r for r in rows if all(r[k]==str(v)for k,v in kw.items()))
def vec(r,w='kg'):
 m=float(r[w])
 return [m,*[m*float(r[t])for t in 'xyz']]
def direct(r,fields):return [float(r[t])for t in fields.split()]
def agg(rows):return list(map(fsum,zip(*rows,strict=True)))
def neg(a):return [-x for x in a]
def show(k,a):
 print(k,'kg/X/Y/Z',*[round(v,6) for v in (a[0],*[x/a[0]for x in a[1:]])])
def unique(rows,*keys):
 tags=[tuple(r[k]for k in keys)for r in rows]
 assert len(tags)==len(set(tags))
def check(a,b):
 assert abs(a[0]-b[0])<2e-6 and max(abs(x-y)for x,y in zip(a,b))<.002,(a,b)
old=r54/'S49F/studies/s49'
g=read(old,'in/mech/overlay_ledger')
base=read(old,'in/ledger')
ret=[i for i in base if ('backup_'in i['id'] and not i['id'].endswith('HTH'))or i['id']in ('Lwall','Rwall')]
assert abs(fsum(float(r['kg'])for r in ret)+float(g[1]['delta']))<1e-6
start=fsum(float(i['delta'])for i in g[:8])
d=read(r54/'EE51/hardware/electrical/ee51/tables','changes')[0]
assert abs(start-float(d['kg']))<1e-6
b=read(r56/'S51/studies/s51/out','bridge')
legacy=agg(direct(r,'kg dMx dMy dMz')for r in b if r['scope']=='legacy support charge')
wall=agg(direct(r,'kg dMx dMy dMz')for r in b if r['scope']in ('legacy wall charge','uncertain original wall excess retained'))
axle=read(r56/'G52/studies/g52/results','removed_mass')
unique(axle,'id')
placed=agg(vec(i)for i in axle)
ht=fsum(float(i['kg'])for i in base if i['id'].endswith('_HTH') and 'backup_' in i['id'])+float(g[7]['delta'])
assert abs(float(g[2]['delta'])+ht-placed[0])<1e-6
corr=agg([neg(legacy),neg(placed)])
print('G49 carried into EE51 kg, prior retirement, placed, correction and net wall charge',start,-legacy[0],placed[0],round(corr[0],9),round(wall[0],9))
s51=read(r56/'S51/studies/s51/out','cross53')
parent=vec(get(s51,placement='reference',unit='5.0',load='park_test'),'pkg')
show('S51 original',parent)
show('S51 same placed basis',agg((parent,corr)))

ed=[k for k in read(e,'delta_mass')if k['start']=='G53']
unique(ed,'group','item')
print('EE54 shared IDs across generations',sum(n>1 for n in Counter(r['item']for r in ed).values()))
banks=read(s,'out/bank_mass')
de=agg(vec(r)for r in ed);db=agg(vec(r,'kg_or_delta')for r in banks)
r=read(s,'out/roll')
unique(r,'change','id')
adjust=agg([corr,de,db])
check(adjust,agg(direct(i,'kg dX dY dZ')for i in r))
print('signed kg support, EE54, backfill banks, net',*[round(i[0],8)for i in (corr,de,db,adjust)])
p=read(s,'out/mass');q=read(s,'out/Q_mass')
for i in q:
 a=get(p,**{k:i[k] for k in ('pose','per_drive','extra')})
 check(agg([vec(a),adjust]),vec(i))
print('verified Q mass and moment rows',len(q))
park=dict(pose='park_test',per_drive='5.0',extra=0)
a=vec(get(p,**park));c=vec(get(q,**park))
show('P (two banks short)',a)
show('P plus EE54 alone, G54 P54',agg([a,de]))
show('S52 four-bank Q',c)
show('Q with 2 kg growth',vec(get(q,**(park|dict(extra=2)))))
now=vec(get(read(Path('../L31'),'mass31'),id='head L31'))
new=vec(get(read(l,'heads32'),basis='L32 plus external Node trial'))
diff=agg([new,neg(now)])
show('P with L32 only',agg([a,diff]))
show('Q with L32 controller trial',agg([c,diff]))
print('per drive at 110 kg planning comparison, no extra or 2 kg extra',*[round(5+(110-c[0]-x)/4,5)for x in (0,2)])
bills=read(e,'bom')
priced=[r for r in bills if r['extended_USD']!='TBD' and r['status']!='option']
def price(t,q='qty'):
 for r in t:assert Decimal(r[q])*Decimal(r['unit_USD'])==Decimal(r['extended_USD'])
 return sum(Decimal(r['extended_USD'])for r in t)
pricedold=[r for r in read(e,'retire_cost')if r['extended_USD']!='TBD']
opts=[r for r in bills if r['status']=='option']
bundled=[r for r in bills if r['key']=='CHG']
print('EE54 priced lines, USD, options, open nonoption incl bundled, bundled',len(priced),price(priced),len(opts),len(bills)-len(opts)-len(priced),len(bundled))
print('priced retire vs insert, nominal USD difference',price(pricedold,'quantity'),price([r for r in priced if r['status']=='replace']),price(pricedold,'quantity')-price([r for r in priced if r['status']=='replace']))
print('EE54 WDRV and WH counts, additional each accounted in S52-Q',get(bills,key='WDRV')['qty'],get(bills,key='WH')['qty'],2)
print('supplementary provisional screws grams in mass',1000*sum(float(i['kg'])for i in ed if i['item'].startswith('B49_M4')))

source_allowance=get(read(old,'out/pareto'),family='Head and local provisions')
shared=get(read(l,'heads32'),basis='provision sensitivity')
reserve=float(source_allowance['off_model_kg'])
assert abs(float(shared['kg'])-new[0]-reserve)<1e-8
print('reference mixed allowance kg, if entirely additional and if already carried in Q/L32',reserve,round(c[0]+diff[0]+reserve,6),round(c[0]+diff[0],6))

