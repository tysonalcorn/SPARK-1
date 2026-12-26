# SPDX-License-Identifier: MIT
"""Audit frozen instances, component scopes, mesh duplication, support, machine envelope and hold state."""
from pathlib import Path
import csv,hashlib,zipfile,io,math,struct
from collections import Counter
import numpy as np
def read(path):return list(csv.DictReader(open(path,newline='')))
def write(path,cols,data):
 with open(path,'w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(cols.split());w.writerows(data)
def keys(tag):return zipfile.ZipFile('results/'+tag+'.zip').read('order.txt').decode().splitlines()
def sha(s):return hashlib.sha256(s).hexdigest()
a,b=keys('S47-narrow'),keys('S47')
assert len(a)==len(set(a))==2113 and len(b)==len(set(b))==2162
assert set(keys('S47-recovery'))==set(a)|set(keys('bridge-test'))
for label,ids in [('narrow-',a),('',b)]:
 r=read('results/'+label+'exchange.csv')
 assert len(r)==len(ids)-2 and set(x['body']for x in r)==set(ids)-{'D24_exclusion','S25_dummy'}
 assert all(i['native_valid']==i['step_valid']=='True'for i in r)
 assert all(float(i['bounds_delta_mm'])<.002 and float(i['volume_relative'])<.0002 for i in r)
 print(label,len(r),max(float(i['volume_relative'])for i in r))
for k,n in [('install',555),('narrow-check',563),('relief-installed',119)]:
 r=read('results/'+k+'.csv')
 assert len(r)==n and max(float(i['mm3'])for i in r)<.001
for k,n in [('R50-trial',24),('bridge-trial',22),('EE48-seat',8),('moved-seat',4)]:
 r=[i for i in read('results/'+k+'.csv')if float(i['mm3'])>.001]
 assert len(r)==n
 if k=='bridge-trial':assert set(x['other']for x in r)=={'D24_exclusion'}
s=read('results/bridge-stages.csv')
assert len(s)==111
for j in ('early driver','cold-offboard','deck staged driver','early top load','tray before module','module block after USB removal','post before tray'):
 assert [int(r['hits'])for r in s if r['test']==j] and not any(int(r['hits'])for r in s if r['test']==j)
for i in read('results/configurations.csv'):assert int(i['release'])==0
m={};p=[]
for t,name in [('crown','crown'),('plates','oriented'),('alternate','alternate'),('service','service'),('rear','rear')]:
 z=zipfile.ZipFile('print/'+name+'.zip')
 for r in read('print/'+t+'.csv'):
  k=r['id'];data=z.read(k+'.stl');assert sha(data)==r['mesh_sha256']
  n=struct.unpack('<I',data[80:84])[0];assert len(data)==84+50*n and n==int(r['triangles'])
  tri=np.ndarray((n,3,3),dtype='<f4',buffer=data,offset=96,strides=(50,12,4))
  edges=Counter((tuple(x),tuple(y)) for f in tri for x,y in zip(f,f[[1,2,0]]))
  assert all(num==1 and edges.get((y,x),0)==1 for (x,y),num in edges.items())
  assert float(r['edge_after_half_mm'])>0 and float(r['max_deposited_z'])<256 and r['release']=='0'
  assert [float(r[x]) for x in ['first_C','run_C','high_C','bed_C']]==[240,235,240,85]
  m[t,k]=r
for branch,parts in [('630',['crown','plates']),('714 B48',['alternate','plates']),('714 D52',['alternate','plates','service'])]:
 names=set()
 for t in parts:
  for (s,k),r in m.items():
   if t!=s:continue
   if s=='plates' and (k.endswith(('_cover','_cowl')) or (k=='shield'and branch=='630')):continue
   if s=='alternate'and branch=='714 D52'and ('service',k)in m:continue
   assert k not in names and k in (a if branch=='630'else b),k
   names.add(k)
   p.append([branch,k,1,('oriented'if s=='plates'else s)+'.zip',r['rotation'],r['mesh_sha256'],r['seconds'],r['total_g'],r['support_xy_g'],r['edge_after_half_mm'],r['max_deposited_z'],0])
 R=[x for x in p if x[0]==branch]
 print(branch,len(R),'time_h',sum(float(i[6])for i in R)/3600,'mass',sum(float(i[7])for i in R),'support',sum(float(i[8])for i in R),'edge',min(float(i[9])for i in R))
for tag in ['plates','alternate']:
 print(tag,'six',sum(float(m[tag,k]['total_g'])for t,k in m if t=='alternate'))
for (s,k),r in m.items():
 if s=='rear':
  assert k in keys('S47-lower-study')
  p.append(['630 lower trial only',k,1,'rear.zip',r['rotation'],r['mesh_sha256'],r['seconds'],r['total_g'],r['support_xy_g'],r['edge_after_half_mm'],r['max_deposited_z'],0])
assert len(p)==37
assert len(keys('S47-wide-D52'))==2163 and len(keys('S47-lower-study'))==2159
write('print/index.csv','scope part count stl_archive orientation sha256 time_s mass_g supportXY_g min_edge_mm height_mm release',p)
print('native overlays',len(keys('S47-recovery')), len(keys('EE48-moved-key')))

# Additional containment, travel and pose witnesses, including deliberate failures.
assert len(read('results/side-restudy.csv'))==80 and all(int(i['hits'])==0 for i in read('results/side-restudy.csv'))
for name,n in [('T8-bridge-trial',54),('D52-trial',44)]:
 q=read('results/'+name+'-exchange.csv')
 assert len(q)==n and all(x['step']==x['brep']=='True'and float(x['bounds_error_mm'])<.002 and float(x['relative_error'])<.0002 for x in q)
checks=read('results/park-angle.csv')
assert len(checks)==16
for state in ('S47-wide-D52','S47-lower-study'):
 r={int(i['degrees']):i for i in checks if i['state']==state}
 assert len(r)==8 and int(r[1]['hits'])==3 and 152.31<float(r[1]['jaw_sleeve_mm3'])<152.32
 assert int(r[0]['hits'])==0 and int(r[-2]['hits'])==0
assert abs(min(float(i['gap_mm'])for i in read('results/local-separation.csv') if float(i['near_deg'])==-1.5)-2.19609)<.0001
assert len(read('results/local-separation.csv'))==504
assert any(i['state']=='D52 S47'and float(i['margin_N'])<0 for i in read('results/ear.csv'))
print('seat, roller, grip and overlay regressions recorded')

