"""Cross-check M56 revised service witness counts. Independent CAD rerun is optional."""
from pathlib import Path
import csv,sys,re
from decimal import Decimal
p,e=map(Path,sys.argv[1:])
def read(k):return list(csv.DictReader(k.open()))
source=read(p/'challenge.csv')
def witness(k,m='M'):return int(next(r for r in source if r['model']==m and r['case']==k)['collisions'])
lines=Path(__file__).with_name('reinstate61.txt').read_text().splitlines()
for w,label in ((80,'standing'),(230,'flat')):
    for c in [0,50]:
        start=str(('module width, end clearance',w,c))+' '
        line=next(l for l in lines if l.startswith(start))
        assert int(line[len(start):].split()[0])==witness(label+str(c))
print('M56 bare and fan-space witnesses match, ordered standing then flat',*[witness(k+str(c)) for k in ['standing','flat']for c in [0,50]])
for d in (0,1,1.9):
    s=str(('bottom insertion, each side +, top +',d,0))
    n=int(next(l for l in lines if l.startswith(s))[len(s):].split()[0])
    assert n==(4 if d>1 else 0)
print('M56 restoration and drive envelope',sum('restored overlap' in l and ' 0 []' in l for l in lines),witness('OEM_controls_25'))
assert any('0, 25) '+str(witness('OEM_controls_25'))+' 'in n for n in lines)
for k in ('LF','RF','LB','RB'):
    q=[witness(k+'-'+t,'D')for t in ('raw','staged','lid-removed')]
    assert q==([1,0,0]if k[1]=='F' else [2,1,0])
    print('D200 removal subsets',k,*q)
prices=read(e/'scoped_prices.csv')
assert all(r['add_to_canonical']==r['release']=='0'for r in prices)
cost={r['option']:Decimal(r['partial']) for r in prices}
assert cost['B30 installed']*4==cost['B30 4 complete pairs']
assert cost['V1 module']*2==cost['V2 or V2x modules']
print('separate reference increments, USD six spare units and EUR alternative wired unit',cost['B30 installed']*3,cost['V2 plus alternative AC']-cost['V2 or V2x modules'])

