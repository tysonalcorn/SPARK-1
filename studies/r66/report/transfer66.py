# SPDX-License-Identifier: MIT
"""Independent cassette and motor interference check. U-transfer variant is a trial in S61-C only."""
import math,csv,sys
from pathlib import Path
S,E=map(Path,sys.argv[1:])
def rows(root,file):
 with (root/(file+'.csv')).open() as f:return list(csv.DictReader(f))
geo={r['id']:tuple(float(r[i])for i in 'xyzXYZ')for r in rows(S,'S61-C_index')}
assert len(geo)==2475
dx={r['id']:tuple(map(float,r['bounds'].split())) for r in rows(E,'U_transfer0')}
assert len(dx)==30
for k in ('D58_pack','D58_base','strap0','strap1'):
 assert max(abs(u-v-(5 if i%3==2 else 0))for i,(u,v)in enumerate(zip(dx[k],geo[k])))<.0001
def pairs(b):
 return [n for n,a in geo.items()if min(min(a[i+3],b[i+3])-max(a[i],b[i])for i in range(3))>1e-4]
for side,key in ((1,'LB_motor'),(-1,'RB_motor')):
 m=geo[key];j=dx['joint'+str(side)]
 assert min(abs(m[1]),abs(m[4]))==85
 assert j[0]==-210 and j[3]==-186 and j[5]==96 and j[2]==81
 print(key,'nominal joint gap',85-max(abs(j[1]),abs(j[4])))
 # Horizontal cylinder cap occupying the motor cable gauge from X -211 to -185, centered at Z75.
 radius=.5*(j[5]-j[2])
 for lift in (0,5):
  cut=(j[5]+j[2])/2-5+lift-83
  seg=radius**2*math.acos(cut/radius)-cut*math.sqrt(radius**2-cut**2)
  print('lift',lift,'both 18/30 axial reservations with joint, mm3',round(seg*(j[3]-j[0]),4))
 # Before fitting ANY service supports, sliding toward Y0 then downward.
 # This is a conservative prism, no vehicle motion or actual access authorization.
 for pad in (0,16,20):
  b=(-211-pad,25 if side==1 else -85,-100,-185+pad,85 if side==1 else -25,83+pad)
  print('pre-jig pull+drop reservation at extra XZ margin',pad,pairs(b))
  assert pairs(b)==([]if pad<=16 else ['D58_base'])
assert sum(r['group']=='motor' and int(r['lower'])>0 for r in rows(S,'sweeps'))==32
print('motor lower withdrawal samples obstructed',32,'of 36')
for a in (.1,.2):
 for t in rows(E,'holding'):
  if t['loss']=='outer' and abs(float(t['ag'])-a)<1e-8:
   assert abs(float(t['min_mm'])-(32-20-a*93))<1e-6
 print('outer pair lost projected mm',a,round(32-20-93*a,2))
for d in (0,.1):
 limit=math.degrees(math.asin((.25-d)/77))
 print('registration mm, limiting yaw deg, lag mm',d,round(limit,4),round(2*(.25-d),3))
for k in ('inner','outer'):
 for s in ('1','-1'):
  assert sum(n.startswith(k+'_') and n.endswith('_'+s) and (n.endswith('_-1')==(s=='-1')) for n in dx)==3

