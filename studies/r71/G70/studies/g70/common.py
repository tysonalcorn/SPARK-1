# SPDX-License-Identifier: MIT
"""Portable local files only. No connection to hardware."""
from pathlib import Path
import csv,hashlib
root=Path(__file__).resolve().parent
basis=root/'basis';out=root/'results'
out.mkdir(exist_ok=True)
def rows(name,source=out):
 with open(source/(name+'.csv'),encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def src(name):return rows(name,basis)
def save(file,table):
 t=list(table);assert t
 with open(out/(file+'.csv'),'w',newline='')as f:
  w=csv.DictWriter(f,[k for k in t[0]if k!='release']+['release'],lineterminator='\n')
  w.writeheader()
  for r in t:
   w.writerow({k:round(x,8) if isinstance(x,float)else x for k,x in r.items()}|{'release':0})
 print(file,len(t),flush=True)
def pin():
 for s in (root/'INPUTS.sha256').read_text().splitlines():
  h,p=s.split();assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
def mass(which='growth'):
 r=next(r for r in src('mass')if r['pose']=='park'and r['head']=='high'and r['case_mass']==which)
 return [float(r[k])for k in ['kg','x','y','z']]

