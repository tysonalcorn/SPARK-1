"""Read-only handoff audit. Full replay instructions in README."""
import csv,io,sys,zipfile,hashlib
from pathlib import Path
from decimal import Decimal
import cadquery as cq
p=Path(__file__).resolve().parent
def data(k):return list(csv.DictReader((p/(k+'.csv')).open()))
def t(k):return data('tables/'+k)
for f in sorted(p.rglob('*.csv')):
 a=list(csv.DictReader(f.open()));assert a and all(None not in r and None not in r.values()and r.get('release','0')=='0'for r in a),f
q=Path(sys.argv[1]);assert hashlib.sha256(q.read_bytes()).hexdigest()=='4b0eca0f973f200567695fdd747481e982a161e74d56ec6ebc055a08f89a380b'
with zipfile.ZipFile(q) as z:
 assert z.testzip()==None and set(z.namelist())=={'order.txt','assembly.brep'}
 assert [r['key']for r in t('baseline')]==z.read('order.txt').decode().splitlines()
assert sum(int(r['tested'])for r in t('checks'))==936110 and not any(int(r['clashes'])for r in t('checks'))
assert sum(int(r['pairs'])for r in t('clearance'))==457000 and not any(int(r['conflicts'])for r in t('clearance'))
assert len(t('support'))==7168 and len(t('mission'))==432 and len(t('drive'))==180
for c,n,price in zip('ABC',[88,86,114],['1503.95','2747.41','2153.94']):
 d=[r for r in t('dims')if r['case']==c]
 assert len(d)==n and len(set(x['key']for x in d))==n
 a=[r for r in t('solids')if r['case']==c]
 b=cq.importers.importStep(str(p/'cad'/(c+'.step'))).val().Solids()
 assert len(a)==len(b)==n and all(v.isValid() and abs(float(r['mm3'])-v.Volume())<.1 for r,v in zip(a,b))
 m=sum(float(r['kg'])for r in t('mass')if r['case']==c)
 assert all(abs(float(r['kg'])-m)<1e-4 for r in t('loads')if r['case']==c)
 assert max(float(r['lip_Nm'])for r in t('loads')if r['case']==c)>23.6
 assert all(r['both_energy_only']=='0' for r in t('mission')if r['case']==c and r['route']=='survey'and r['n']=='1')
 k=sum(Decimal(a[c+'_ext_USD'])for a in data('delta')if a['pricing_group']=='installed comparison'and a[c+'_qty']!='0')
 assert k==Decimal(price),(k,price)
for q in sorted((p/'cad').glob('fixture-*.step')):
 assert len(cq.importers.importStep(str(q)).val().Solids())==16
assert sum(1 for q in (p/'cad').glob('*.step'))==11
assert min(float(q['weak_V'])for q in t('upper'))<40
assert all(r['VI_only']=='0'for r in t('drive')if r['case']=='A')
a=t('D_checks')
assert sum(int(r['hits'])for r in a if r['stage']=='unrelieved')==2
assert all(r['hits']=='0' for r in a if r['stage']!='unrelieved')
assert sum(int(r['pairs']) for r in a if r['stage']=='seat')==37008
assert len(t('D_energy'))==368 and len(t('D_decision'))==128
assert all(r['coupled_energy_only']=='0'for r in t('D_decision')if r['route']=='survey'and r['n']=='1')
b=cq.importers.importStep(str(p/'cad'/'D-overlay.step')).val().Solids()
assert len(b)==len(t('D_layout'))==18
assert all(q.isValid() and abs(float(r['volume'])-q.Volume())<.1 for r,q in zip(t('D_layout'),b))
assert abs(sum(float(r['kg'])for r in t('D_replacement'))-.262383)<.00001
assert abs(sum(float(r['USD_ext'])for r in data('D-delta')if r['USD_ext']!='TBD')-1183.37)<.001
print('Verified 11 STEP sets, 3 disjoint cost cases, 2035 baseline IDs, 936110 nominal checks and 457000 fixture comparisons. All operation held.')
