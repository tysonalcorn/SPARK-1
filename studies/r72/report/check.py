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
jobs={'mass72': ['G71/studies/g71/results', 'S67/studies/s67/out', 'EE72/hardware/electrical/ee72/tables'], 'beam72': ['G71/studies/g71/results'], 'corner72': ['G71/studies/g71/results'], 'closure72': ['S67/studies/s67/out'], 'bar72': ['S67/studies/s67/out'], 'loads72': ['S67/studies/s67/out'], 'rails72': ['EE72/hardware/electrical/ee72/tables'], 'bus72': ['EE72/hardware/electrical/ee72/tables'], 'route72': ['EE72/hardware/electrical/ee72/tables'], 'cap72': ['G71/studies/g71/results', 'EE72/hardware/electrical/ee72/tables'], 'value72': ['G71/studies/g71/results', 'S67/studies/s67/out', 'EE72/hardware/electrical/ee72/tables'], 'neck72': ['L49/studies/l49'], 'supply72': ['L49/studies/l49']}
if "--sill" in sys.argv:jobs.update({'contact72': ['G71/studies/g71/results']})
if "--native" in sys.argv:jobs.update({'key72': ['G71/studies/g71/results'], 'pivot72': ['G71/studies/g71/results'], 'door72': ['S67/studies/s67/exchange'], 'pack72': ['EE72/hardware/electrical/ee72'], 'catch72': ['L49/studies/l49']})
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'scripts. See GEOMETRY.md for optional checks. No build or motion approval.')

