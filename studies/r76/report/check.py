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
jobs={'sequence76': ['G76/studies/g76/out', 'G77/studies/g77/out'], 'price76': ['G76/studies/g76/out', 'G77/studies/g77/out'], 'bearing76': ['G76/studies/g76/out'], 'pilot76': ['G76/studies/g76/out', 'G77/studies/g77/out'], 'bend76': ['EE76/hardware/electrical/ee76/tables'], 'consent76': ['EE76/hardware/electrical/ee76/tables'], 'gaze76': ['L53/studies/l53'], 'cost53': ['L53/studies/l53', 'EE76/hardware/electrical/ee76/tables', 'S71/studies/s71/out'], 'cam76': ['L53/studies/l53', 'EE76/hardware/electrical/ee76/tables'], 'link76': ['S71/studies/s71/out', 'G77/studies/g77/out'], 'overlap76': ['S71/studies/s71/out', 'EE76/hardware/electrical/ee76/tables'], 'station76': ['S71/studies/s71/out'], 'return76': ['S71/studies/s71', 'EE76/hardware/electrical/ee76/tables']}
if "--loads" in sys.argv:jobs.update({})
if "--native" in sys.argv:jobs.update({'window76': ['G76/studies/g76/out'], 'pull76': ['EE76/hardware/electrical/ee76'], 'desk76': ['EE76/hardware/electrical/ee76'], 'eye76': ['L53/studies/l53'], 'pivot76': ['L53/studies/l53'], 'profile76': ['G76/studies/g76/out', 'G77/studies/g77/out'], 'd71': ['S71/studies/s71'], 'loom76': ['S71/studies/s71', 'EE76/hardware/electrical/ee76']})
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'scripts. See GEOMETRY.md for optional checks. No build or motion approval.')

