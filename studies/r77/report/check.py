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
jobs={'allocation': ['G78/studies/g78', 'G79/studies/g79', 'EE77/hardware/electrical/ee77'], 'early': ['G78/studies/g78', 'G79/studies/g79', 'EE77/hardware/electrical/ee77'], 'thread': ['G78/studies/g78', 'G79/studies/g79', 'EE77/hardware/electrical/ee77'], 'packing': ['G78/studies/g78', 'G79/studies/g79', 'EE77/hardware/electrical/ee77'], 'cost': ['G78/studies/g78', 'G79/studies/g79', 'EE77/hardware/electrical/ee77'], 'labor': ['G78/studies/g78', 'G79/studies/g79', 'EE77/hardware/electrical/ee77'], 'catalog': ['EE77/hardware/electrical/ee77'], 'desk': ['EE77/hardware/electrical/ee77'], 'witness': ['EE77/hardware/electrical/ee77'], 'camera': ['EE77/hardware/electrical/ee77'], 'guard': ['EE77/hardware/electrical/ee77'], 'returns': ['EE77/hardware/electrical/ee77'], 'fit': ['L54/studies/l54', 'EE77/hardware/electrical/ee77'], 'closing': ['L54/studies/l54', 'EE77/hardware/electrical/ee77'], 'headprice': ['L54/studies/l54', 'EE77/hardware/electrical/ee77'], 'station': ['S72/studies/s72', 'G78/studies/g78', 'G79/studies/g79', 'EE77/hardware/electrical/ee77', 'L54/studies/l54'], 'budget': ['S72/studies/s72', 'G78/studies/g78', 'G79/studies/g79', 'EE77/hardware/electrical/ee77', 'L54/studies/l54'], 'panel': ['S72/studies/s72', 'G78/studies/g78', 'G79/studies/g79', 'EE77/hardware/electrical/ee77', 'L54/studies/l54'], 'palette': ['S72/studies/s72', 'G78/studies/g78', 'G79/studies/g79', 'EE77/hardware/electrical/ee77', 'L54/studies/l54']}
if "--loads" in sys.argv:jobs.update({})
if "--native" in sys.argv:jobs.update({'rail': ['L54/studies/l54'], 'trim': ['S72/studies/s72']})
if '--legacy' in sys.argv:jobs.update({'lower': ['G78/studies/g78', 'G79/studies/g79']})
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'scripts. See GEOMETRY.md for optional checks. No build or motion approval.')

