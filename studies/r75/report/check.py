# SPDX-License-Identifier: MIT
"""Python 3.10+. Computation only. No network or equipment interface."""
from pathlib import Path
import csv, hashlib, subprocess, sys
if not __debug__:raise RuntimeError('Assertions required')
r=Path(__file__).resolve().parents[1]
with (r/'scope.csv').open()as f:staged=[s for s in csv.DictReader(f) if s['exact_copy']]
for s in staged:
 data=(r/s['exact_copy']).read_bytes()
 assert len(data)==int(s['bytes']) and hashlib.sha256(data).hexdigest()==s['sha256'],s['exact_copy']
jobs={'stack75': ['G75/studies/g75/out'], 'shop75': ['G74/studies/g74/results', 'G75/studies/g75/out'], 'lots75': ['S70/studies/s70/parts', 'S70-G75', 'G75/studies/g75/out'], 'lines75': ['EE75/hardware/electrical/ee75/tables', 'S70-G75/updated.csv'], 'logic75': ['EE75/hardware/electrical/ee75/tables'], 'tube75': ['G75/studies/g75/out'], 'mass75': ['G74/studies/g74/results', 'G75/studies/g75/out', 'S70/studies/s70/out', 'S70-G75', 'EE75/hardware/electrical/ee75/tables'], 'power75': ['EE75/hardware/electrical/ee75/tables'], 'panel75': ['G74/studies/g74/results', 'G75/studies/g75/out'], 'optics75': ['L52/studies/l52'], 'cost52audit': ['L52/studies/l52', 'S70-G75'], 'linkbudget75': ['L52/studies/l52', 'EE75/hardware/electrical/ee75/tables']}
if "--loads" in sys.argv:jobs.update({'load75': ['G74/studies/g74/results']})
if "--native" in sys.argv:jobs.update({'key75': ['L52/studies/l52'], 'bay75': ['S70/studies/s70', 'L52/studies/l52'], 'eye75': ['L52/studies/l52'], 'passage75': ['G74/studies/g74/results', 'G75/studies/g75/out'], 'root75': ['G74/studies/g74/results', 'G75/studies/g75/out'], 'dock75': ['S70/studies/s70', 'EE75/hardware/electrical/ee75'], 'helix75': ['EE75/hardware/electrical/ee75']})
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'scripts. See GEOMETRY.md for optional checks. No build or motion approval.')

