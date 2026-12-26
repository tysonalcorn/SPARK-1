# SPDX-License-Identifier: MIT
"""Recompute L23 replacement and growth sensitivities directly from frozen first moments."""
import hashlib,csv,io,zipfile,sys,math
from pathlib import Path
i=Path(sys.argv[1]);assert hashlib.sha256(i.read_bytes()).hexdigest()=='8f179f7dfc2cd6c3b3b28d25509107801c27d863435cb094469953fda76aac39'
Z=zipfile.ZipFile(i)
assert Z.testzip()==None
for key,h in (('draft.zip','276931907bfc182dcfb18a54746f8bdf16283ee8863d16480d5de245a939583e'),('finish.zip','3c0d8e9ef77891a53841ada552a319d69489d1eb0cac730548b44c29092c6833'),('S45-visibility.csv','65fb6c0903da03d4ac5caa6969844c859c3f8f22bdab7b29b51cf5f3bca4272f')):
 a=Z.read(key);assert hashlib.sha256(a).hexdigest()==h
 Path('collar').mkdir(exist_ok=True);(Path('collar')/key).write_bytes(a)
def read(k):return list(csv.DictReader(io.StringIO(Z.read(k+'.csv').decode())))
def xyz(d):return [1]+[float(d[k])for k in 'xyz']
d=[0]*4
for p,s in [('centres',1),('L22-centres',-1)]:
 for q in read(p):
  for k,v in enumerate(xyz(q)):d[k]+=v*float(q['g'])*s/1000
print('head-only differential kg and kg.mm',d)
assert abs(d[0]+.096738449)<.0000001
def ky(v):return tuple(v[i]for i in ('model','pack','level','pose','load'))
a={ky(q):q for q in read('integration')if q['band']=='schedule'}
rows=[]
for r in csv.DictReader(open('load/cases.csv')):
 m=[x*float(r['kg'])+y for x,y in zip(xyz(r),d)]
 m[0]-=.5;m[3]-=470
 for t in read('allowance'):
  level=r['level'];v=float(t[level+'_kg'])
  m[0]+=v;m[3]+=v*float(t['z'])
  if t['group']=='thermal':
   v=dict(low=.05,mid=.15,high=.30)[level]
   m[0]-=v;m[3]-=600*v
 kg=m[0];v=[kg]+[x/kg for x in m[1:]]
 exp=a[ky(r)]
 err=max(abs(e-float(exp[k]))for e,k in zip(v,['kg','x','y','z']))
 rows.append([*ky(r),r['prop_kg'],*[round(e,7)for e in v],round(kg*(v[3]-300)/1000,7),err,0])
assert len(rows)==360 and max(r[-2] for r in rows)<1e-5,max(r[-2]for r in rows)
with open('results/guard-cases.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow('model pack level pose load payload_kg kg x y z moment_above_Z300_kgm max_replay_difference release'.split());w.writerows(rows)
print(len(rows),max(r[-2]for r in rows))
