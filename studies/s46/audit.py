# SPDX-License-Identifier: MIT
"""Verify this specific research snapshot. Run from studies/s46. See REPLAY.md for geometry rechecks."""
import csv,io,zipfile,hashlib,json,sys,math,struct
from pathlib import Path
from collections import Counter
def rows(k):return list(csv.DictReader(open(k+'.csv',encoding='utf-8-sig')))
def sha(k):return hashlib.sha256(Path(k).read_bytes()).hexdigest()
assert sha('results/S46-full.zip')=='70772036e3aba338971540f8f2e038910d70fc0bcb636e705dd1d5c0b4af9fc8'
def ids(k):
 with zipfile.ZipFile(k+'.zip')as a:
  assert not a.testzip()
  n=a.read('order.txt').decode().splitlines()
  assert len(n)==len(set(n))
  return n
N=ids('results/S46-full')
assert len(N)==2035
r=rows('results/exchange')
m=rows('ledger/joined-ids')
assert len(r)==2033 and [i['cad_id']for i in m]==N
assert len(set(i['module']for i in r))==6 and set(N)-{i['body']for i in r}=={'D24_exclusion','S25_dummy'}
assert all(i['step_valid']=='True' and i['native_valid']=='True' and float(i['volume_relative'])<.0001 and float(i['bounds_delta_mm'])<.0001 for i in r)
assert len({i['body']for i in r})==2033
show={q['id']:int(q['removable'])for q in rows('results/index')}
assert len(show)==2033 and sum(show.values())==488 and all(show[i['body']]==int(i['module'].startswith('skin'))for i in r)
for name,c in [('upper',151),('lower',117)]:
 a=rows('results/installed-'+name)
 assert len(a)==c and all(float(i['mm3'])<.001 for i in a)
assert len(rows('results/surfaces'))==2089 and len(rows('results/change'))==51
for tag,tests,key in [('staging',179,'hits'),('service',18,'hit_boxes'),('pod-tests',138,'hits')]:
 a=rows('results/'+tag);assert len(a)==tests
 if tag=='service':assert [int(x[key]) for x in a]==[0,15,0,0,37,25,12,0,2,2]+[0]*8
 if tag=='staging':assert sum(int(x[key])>0 for x in a)==11 and all(x['test']=='cart' for x in a if int(x[key]))
 if tag=='pod-tests':assert Counter(x['group']for x in a if int(x[key]))=={'driver-final':6,'driver-open':4}
print('Native records, STEP register, skin mapping, contact witnesses and service gates agree.')
m0=sum(float(r['kg'])for r in m)
assert abs(m0+11.0767493253+40+.5-103.35524)<.0001
assert len(rows('ledger/joined-summary'))==18 and len(rows('ledger/cases'))==405
assert len(rows('collar/fit')) and len(rows('collar/loss'))==8
assert len(rows('traction/interference'))==453 and len(rows('traction/parts'))==139
assert sum(len(ids('traction/'+tag))for tag in ('aft','flat','edge'))==139
assert len(rows('traction/sweep'))==534 and len(rows('traction/energy'))==192
assert len(rows('results/doorway'))==21
assert sum(float(x['worst_Nm'])>23.6 for x in rows('results/reaction') if x['challenge']=='positive_witness')==3
assert all(x['release']=='0'for x in rows('delta'))
print('Mass assignments',round(m0,6),'kg. All three packaging alternatives remain excluded.')
plates=rows('print/plates')
with zipfile.ZipFile('print/oriented.zip')as a:
 assert len(plates)==len(a.namelist())==13
 for row in plates:
  b=a.read(row['id']+'.stl');assert hashlib.sha256(b).hexdigest()==row['mesh_sha256']
  assert row['id']in N and row['release']=='0' and int(row['qty'])==1
  assert 84+50*int(row['triangles'])==len(b)
  assert (row['tool'],row['first_C'],row['run_C'],row['bed_C'])==('T0','240','235','85')
  assert float(row['edge_after_half_mm'])>18.9 and float(row['max_deposited_z'])<256
  edges=Counter()
  for x in struct.iter_unpack('<12fH',b[84:]):
   for c,d in ((3,6),(6,9),(9,3)):edges[tuple(sorted([x[c:c+3],x[d:d+3]]))]+=1
  assert set(edges.values())=={2},row['id']
assert sum(int(x['seconds'])for x in plates)==97085
assert abs(sum(float(x['total_g'])for x in plates)-797.62)<.01
print('13 closed meshes, 97085 simulated seconds, 797.62 g. No fabrication release.')
if '--native'in sys.argv:
 from assembly import *
 D=load(Path('results/S46-full.zip').read_bytes())
 assert list(D)==N and all(q.isValid()for q in D.values())
 replay,_,_=assemble()
 assert list(D)==list(replay)
 for k,q in replay.items():
  assert math.dist(bbox(q),bbox(D[k]))<.001 and abs(q.Volume()-D[k].Volume())<.001,k
 print('Full native replay and validity agree.')


# Supplemental integrated variant. Preserve adverse witnesses as regression tests.
assert sha('split/S46-split.zip')=='b678694e5f5c10d5c91e5a44fbaf508b4f743aacc6f9fb43384fb1824de3c18b'
split=set(ids('split/S46-split'))
electrical=set(ids('split/electrical-alternate'))
q=rows('results/split-step')
assert len(q)==48 and len(split)==2063
assert len(split-set(N))==28 and all(float(x['relative_error'])<.0001 and float(x['bbox_change_mm'])<.0001 for x in q)
assert sum(int(x['replaces_id'])for x in q)==20
for fn,n in [('electrical',34),('split-installed',224),('split-upper',86)]:
 a=rows('results/'+fn)
 assert len(a)==n and all(float(i['mm3'])<.0001 for i in a)
assert len(electrical)==2077 and split-electrical=={'L_space','R_space'}
assert electrical-split==set(x['id']for x in rows('results/electrical-map'))
a=rows('results/split-service')
assert len(a)==96 and Counter(x['group']for x in a if int(x['hits'])>0)=={'drawer-closed':2,'drawer-flash':2}
a=rows('results/split-routes')
assert len(a)==30 and not any(int(i['hits'])for i in a)
a=rows('results/electrical-check')
assert len(a)==194 and Counter(x['stage']for x in a if int(x['hits'])>0)=={'loom offset excluding its end connector':20}
assert [round(float(x['S46D_kg']),3)for x in rows('results/electrical-totals')]==[103.593,104.305]
assert round(sum(float(x['reference_usd'])for x in rows('results/D-comparison')if x['reference_usd']!='TBD'),2)==1183.37
plates=rows('split/plates')
with zipfile.ZipFile('split/oriented.zip')as a:
 assert len(plates)==len(a.namelist())==6
 for row in plates:
  b=a.read(row['id']+'.stl');assert hashlib.sha256(b).hexdigest()==row['mesh_sha256']
  assert row['id']in N and row['release']=='0' and int(row['qty'])==1
  assert 84+50*int(row['triangles'])==len(b)
  assert (row['tool'],row['first_C'],row['run_C'],row['bed_C'])==('T0','240','235','85')
  assert float(row['edge_after_half_mm'])>18.4 and float(row['max_deposited_z'])<256
  edges=Counter()
  for x in struct.iter_unpack('<12fH',b[84:]):
   for c,d in ((3,6),(6,9),(9,3)):edges[tuple(sorted([x[c:c+3],x[d:d+3]]))]+=1
  assert set(edges.values())=={2},row['id']
assert sum(int(x['seconds'])for x in plates)==72291
assert abs(sum(float(x['total_g'])for x in plates)-743.37)<.01

for p in Path('.').rglob('SHA256SUMS'):
 for line in p.read_text().splitlines():
  h,name=line.split(maxsplit=1)
  assert sha(p.parent/name.strip().lstrip('*'))==h,name
print('Two alternate maps checked. 6 extra closed meshes, 72291 simulated seconds, 743.37 g. Holds retained.')
if '--native'in sys.argv:
 for f in ['split/S46-split.zip','split/electrical-alternate.zip']:
  alt=load(Path(f).read_bytes())
  assert all(s.isValid()for s in alt.values()) and len(alt)==len(ids(f[:-4]))
 print('Both alternate assemblies read back valid.')

