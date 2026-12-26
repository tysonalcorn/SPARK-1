# SPDX-License-Identifier: MIT
"""Offline engineering-record consistency. Read only. Does not run the CAD kernel or release any part."""
from pathlib import Path
from zipfile import ZipFile
from csv import DictReader
from hashlib import sha256
from collections import Counter
root=Path(__file__).resolve().parent
def rows(p):
 with (root/(p+'.csv')).open(encoding='utf-8-sig') as f:return list(DictReader(f))
def R(p):return rows('results/'+p)
for k,n,h in [('results/joint.zip',2065,'b62204d3262c0a17256b0520f5e95168b5c812062b4e3aaf031b062f19f9e0ad'),('collar/draft.zip',2013,'276931907bfc182dcfb18a54746f8bdf16283ee8863d16480d5de245a939583e')]:
 assert sha256((root/k).read_bytes()).hexdigest()==h
 with ZipFile(root/k) as a:
  assert a.testzip()==None
  keys=a.read('order.txt').decode().splitlines()
 assert len(keys)==len(set(keys))==n
 if n==2065:assert keys==[q['id'] for q in R('index')]
 else:
  visible={q['body']:int(q['removable']) for q in R('L23-visibility')}
  assert Counter(visible.values())=={0:1560,1:451}
  assert set(keys)-set(visible)=={'1654-D24_exclusion','1704-S25_dummy'}
for p,n in [('arm-pairs',247),('body-pairs',552),('L23-eval',144),('cross-option',98),('web-entry',22)]:
 r=R(p)
 assert len(r)==n and max(float(q['mm3']) for q in r)<.0001
assert len(R('cross-order'))==1923
assert sum(int(q['checked'])for q in R('cross-lift'))==592
for p,n in [('actuation',43),('caster-set',84),('keel',10),('panels',11)]:
 a=R('check-'+p);assert len(a)==n and all(r['valid']=='True' for r in a)
for p,n,b in [('access',105,14),('order',80,17)]:
 a=R(p);assert len(a)==n and sum(int(r['hits'])>0 for r in a)==b
print('Native bodies 2065 / 2013. Option and service exclusions preserved.')
for p in ['load/cases','results/guard-cases']:
 a=rows(p);assert len(a)==360
 for t in a:
  assert t['release']=='0'
  moment=float(t['kg'])*(float(t['z'])-300)/1000
  assert abs(moment-float(t.get('z300_kgm') or t['moment_above_Z300_kgm']))<1e-6
core=next(q for q in a if [q[k]for k in 'model pack level pose load'.split()]==['OLD','B60','mid','park','common'])
assert abs(float(core['kg'])-63.0376789)<1e-6
print('720 scheduled gravity cases, all on hold')
for k,h in [('plates','oriented.zip'),('alt-plate','alt-oriented.zip')]:
 with ZipFile(root/'print'/h) as a:
  for r in rows('print/'+k):
   assert sha256(a.read(r['id']+'.stl')).hexdigest()==r['mesh_sha256']
   assert r['release']=='0'
jobs={r['id']:r for r in rows('print/plates')+rows('print/alt-plate')}
assert len(jobs)==9 and sum(int(q['seconds']) for q in jobs.values())==116217
assert round(sum(float(q['total_g']) for q in jobs.values()),2)==1061.90
assert all(q['first_C']=='240' and q['run_C']=='235' for q in jobs.values())
print('9 unique jobs with alternate tray. 1061.90 g 116217 s. No physical plate test.')
for x in (root/'load/CHECKSUMS').read_text().splitlines():
 h,name=x.split('  ');assert sha256((root/'load'/name).read_bytes()).hexdigest()==h
print('Local load digests pass')
a=R('exchange')
assert len(a)==2011 and len(set(q['body']for q in a))==2011
assert {q['body'] for q in a}==set(visible)
assert all(q['step_valid']=='True' and q['native_valid']=='True' for q in a)
assert all(visible[q['body']]==int(q['module'].startswith('skin')) for q in a)
assert max(float(q['bounds_delta_mm'])for q in a)<.001 and max(float(q['volume_relative'])for q in a)<.0001
assert all((root/'exchange'/q['module']).exists()for q in a)
assert len(R('sequence'))==156 and len(R('sequence-detail'))==5270
assert sum(int(q['hits'])for q in R('sequence'))==0
assert len(R('sequence-omissions'))>3000
assert all(float(q['mm3'])<.0001 for q in R('sequence-detail'))
print('2011 STEP records, 156 conditional sequence positions and 5270 detailed comparisons')
