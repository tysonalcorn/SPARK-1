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
s='S57/studies/s57/out'
g='G59/studies/g59'
e='EE60/hardware/electrical/ee60'
jobs={'energy62':[e],'loads62':[g+'/results',s],'grip62':[g],'yaw62':['L38'],'fits62':[e+'/tables',s],'choices62':['L38',g+'/results',s],'capture62':['L38',s]}
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'arithmetic checks. Native CAD requires original models. No build or motion approval.')
