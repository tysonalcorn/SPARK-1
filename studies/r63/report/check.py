# SPDX-License-Identifier: MIT
"""Run from the study root using Python 3.10 or later. No network or motion."""
from pathlib import Path
import csv, hashlib, subprocess, sys
if not __debug__:raise RuntimeError('Assertions required')
r=Path(__file__).resolve().parents[1]
with (r/'scope.csv').open()as f:staged=[s for s in csv.DictReader(f) if s['exact_copy']]
for s in staged:
 data=(r/s['exact_copy']).read_bytes()
 assert len(data)==int(s['bytes']) and hashlib.sha256(data).hexdigest()==s['sha256'],s['exact_copy']
s='S58/studies/s58/out'
g='G60/studies/g60/results'
e='EE61/hardware/electrical/ee61/tables'
u=str(next((r/'EE62').rglob('RS_phase.csv')).parent.relative_to(r))
jobs={'power63':[e],'frame63':[g],'table63':[s],'yaw63':['L39'],'edge63':[s,g],'drive63':[s,g],'bus63':[u,'L39'],'cost63':[s,u],'trip63':[u]}
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'arithmetic checks. Native CAD requires original models. No build or motion approval.')
