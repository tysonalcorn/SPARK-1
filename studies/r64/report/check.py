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
S='S59/studies/s59/out';G='G61/studies/g61/results';E='EE63/hardware/electrical/ee63/tables';L='L40'
jobs={'brace64':['L41'],'support64':[G],'yaw64':[L],'corner64':[G,E],'kin64':[S],'ee64':[E],'bus64':[E],'offset64':[E],'match64':[S,E,G,L]}
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'arithmetic checks. Native CAD requires original models. No build or motion approval.')

