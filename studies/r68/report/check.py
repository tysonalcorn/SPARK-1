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
S='S63/studies/s63/out';G='G66/studies/g66/results';E='EE67/hardware/electrical/ee67/tables';L='L45';H='E67L';Q='EE68/hardware/electrical/ee68/tables'
jobs={'bay68':['.'],'book68':[Q,G,S,L],'dispatch68':[Q],'catalog68':[E,H,G],'service68':[E],'energy68':[E],'module68':[G],'stop68':[G],'station68':[S],'neck68':[L],'door68':[S],'subtotal68':[S,G,L],'cross68':[S,G,L],'print68':[S.rsplit('/',1)[0]]}
for name,args in jobs.items():
 result=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=r).decode().splitlines()
 expected=(r/'report'/(name+'.txt')).read_text().splitlines()
 assert result==expected,(name,next(((i,j)for i,j in zip(expected,result)if i!=j),[len(expected),len(result)]))
 print(name,len(result),'lines verified')
print(len(staged),'exact inputs verified.',len(jobs),'arithmetic checks. Native CAD requires original models. No build or motion approval.')

