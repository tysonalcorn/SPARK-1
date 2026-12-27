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
G='G69/studies/g69/results';S='S65/studies/s65/out';Q='EE70/hardware/electrical/ee70/tables';L='L47/studies/l47';D='G69D/studies/g69d'
jobs={'grip70':[G],'turn70':[S,D,G],'price70':[Q,G],'shaft70':[G,Q],'lip70':[G],'screen70':[Q],'packs70':[Q],'tool70':[S],'swing70':[S],'neck70':[L]}
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'arithmetic checks. For native diagnostics see GEOMETRY.md. No build or motion approval.')

