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
jobs={'choice74': ['G73/studies/g73'], 'basis74': ['S69/studies/s69'], 'reach74': ['S69/studies/s69'], 'monitor74': ['S69/studies/s69'], 'cost74': ['G73/studies/g73', 'S69/studies/s69'], 'field74': ['EE74/hardware/electrical/ee74'], 'supply74': ['EE74/hardware/electrical/ee74'], 'consent74': ['EE74/hardware/electrical/ee74'], 'eye74': ['L51/studies/l51'], 'budget74': ['L51/studies/l51'], 'loads74': ['L51/studies/l51'], 'limit74': ['L51/studies/l51']}
if "--sill" in sys.argv:jobs.update({'witness74': ['G73/studies/g73/results']})
if "--native" in sys.argv:jobs.update({'sequence74': ['G73/studies/g73'], 'index74': ['S69/studies/s69'], 'match74': ['G73/studies/g73', 'S69/studies/s69'], 'socket74': ['S69/studies/s69'], 'lead74': ['S69/studies/s69', 'EE74/hardware/electrical/ee74'], 'carrier74': ['EE74/hardware/electrical/ee74'], 'seat74': ['L51/studies/l51'], 'join74': ['S69/studies/s69', 'EE74/hardware/electrical/ee74', 'L51/studies/l51']})
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'scripts. See GEOMETRY.md for optional checks. No build or motion approval.')

