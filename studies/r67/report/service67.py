# SPDX-License-Identifier: MIT
"""Audit access and distinguish stop counts before and after prototype plate trim."""
from pathlib import Path
from collections import Counter
import sys,csv
S,G,L=map(Path,sys.argv[1:])
def t(d,n):
 with (d/(n+'.csv')).open()as f:return list(csv.DictReader(f))
for d,f,field,n in [(G,'fit','mm3',204),(S,'fits','mm3',370)]:
 r=t(d,f)
 assert len(r)==n and max(float(x[field])for x in r)<1e-5
 print(f,n,'recorded nominal comparison rows clear')
for plan in ['UK','UR','CK','CR']:
 rows=[r for r in t(S,'service')if r['plan']==plan]
 drive=[r for r in rows if r['action']=='driver']
 assert len(drive)==8
 print(plan,'driver routes blocked of 8 early/late',sum(float(r['blocked_early'])>0 for r in drive),sum(float(r['blocked'])>0 for r in drive))
print('S62 CK brake-gauge interference by size',sorted(Counter(r['envelope']for r in t(S,'brakeSections')if float(r['common_mm3'])>1e-5).items()))
for f,groups in [(t(G,'access'),['upper_early','upper_late','brake_first','brake_closed','lead_6.0','lead_10.0']), (t(L,'hubtools44'),['early','late','lead'])]:
 for group in groups:
  rows=[r for r in f if r.get('stage',r.get('phase'))==group];assert rows
  print(group,'blocked %d/%d'%(sum(int(r['hits'])>0 for r in rows),len(rows)))
for variant in ['T2F','T4']:
 def select(f):
  return [r for r in t(G,f)if r['case']==variant and int(r['K'])==180 and r['fault']!='intact' and float(r['gap'])==4]
 a=select('floor'); b=select('trim_residual')
 assert len(a)==len(b)==48
 ix=lambda r:(r['cfg'],r['bias'],r.get('sign',r.get('direction')),r['fault'])
 by={ix(r):r for r in b}
 for r in a:
  s=by[ix(r)]
  ok=min(float(r['floor_mm'])+9,float(r['brake_mm']))>0
  assert int(s['clear'])==ok and int(s['fixed'])==ok*int(r['nominal'])
 print(variant,'ideal / plus clearance / fixed with clearance, of 48',sum(int(r['ideal']) for r in a),sum(int(r['combined']) for r in a),sum(int(r['nominal'])and min(float(r['brake_mm']),float(r['floor_mm']))>0 for r in a))
 print('  trim with clearance, ideal / fixed',sum(int(r['ideal'])for r in b),sum(int(r['fixed'])for r in b))
print('No dynamic, passive hold, clipping under load or withdrawal authorization.')

