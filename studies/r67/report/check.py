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
S='S62/studies/s62/out';G='G65/studies/g65/results';E='EE66/hardware/electrical/ee66/tables';L='L44'
jobs={'hold67':[S],'delta67':[S,G,E],'section67':[S,L],'arrest67':[S],'edge67':[S],'lip67':[S,G],'grip67':[G],'impact67':[G],'service67':[S,G,L],'stand67':[E],'energy67':[E,G],'dispatch67':[E],'catalog67':[S,G,E],'match67':[G,E,S,L],'head67':[L],'yaw67':[L]}
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'arithmetic checks. Native CAD requires original models. No build or motion approval.')

