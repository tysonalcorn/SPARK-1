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
S='S61/studies/s61/out';G='G63/studies/g63/results';E='EE65/hardware/electrical/ee65/tables';L='L43';N='G64/studies/g64/results'
jobs={'anchor66':[G],'door66':[],'sill66':[G,S],'hold66':[S],'transfer66':[S,E],'energy66':[E],'shop66':[L],'head66':[L],'budget66':[G,E,S],'match66':[G,E,S,L],'width66':[N]}
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'arithmetic checks. Native CAD requires original models. No build or motion approval.')

