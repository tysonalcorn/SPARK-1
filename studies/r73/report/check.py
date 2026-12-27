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
jobs={'floor73': ['G72/studies/g72/results'], 'bolt73': ['G72/studies/g72/results'], 'value73': ['G72/studies/g72/results'], 'swing73': ['S68/studies/s68/doors'], 'tasks73': ['S68/studies/s68'], 'stability73': ['G72/studies/g72/results', 'S68/studies/s68'], 'mission73': ['EE73/hardware/electrical/ee73/tables'], 'energy73': ['EE73/hardware/electrical/ee73/tables'], 'pulse73': ['EE73/hardware/electrical/ee73/tables'], 'stop73': ['L50/studies/l50'], 'hold73': ['L50/studies/l50'], 'ledger73': ['EE73/hardware/electrical/ee73/tables', 'L50/studies/l50', 'G72/studies/g72/results', 'S68/studies/s68']}
if "--sill" in sys.argv:jobs.update({'sill73': ['G72/studies/g72/results']})
if "--native" in sys.argv:jobs.update({'seat73': ['G72/studies/g72/results'], 'tip73': ['S68/studies/s68'], 'cuff73': ['S68/studies/s68/cuff'], 'locate73': ['G72/studies/g72/results'], 'nest73': ['S68/studies/s68'], 'dock73': ['EE73/hardware/electrical/ee73'], 'columns73': ['L50/studies/l50'], 'catch73': ['L50/studies/l50']})
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'scripts. See GEOMETRY.md for optional checks. No build or motion approval.')

