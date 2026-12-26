# SPDX-License-Identifier: MIT
"""Independent continuous fixed-section upper bounds within the revised conservative equipment boxes."""
import csv,zipfile,hashlib,io
from itertools import product
def read(path,sha,base):
 b=open('inputs/SPARK-1-'+path+'.zip','rb').read()
 assert hashlib.sha256(b).hexdigest()==sha
 z=zipfile.ZipFile(io.BytesIO(b))
 return lambda n:list(csv.DictReader(io.StringIO(z.read(base+n+'.csv').decode())))
a=read('EE46A-review','e751afed8d9888c8adbcd3b400eb54d46b76571c01e33422e30b16bc3a7ed420','hardware/electrical/ee46a/')
gg=read('G45-frozen','da3f706ebae9e1cf98c349aaa32c97afa5fd4eb3ab9d8dd4dc1f4633a0428136','studies/g45/results/')
def filters(rows):
 for r in rows:
  q=list(map(float,r['bounds'].split()))
  if q[0]<270 and q[3]>-270 and q[1]<158 and q[4]>-158 and q[2]<195 and q[5]>35:
   yield (*q,r['id'])
rig=sorted(filters(a('snapshot/rev-vehicle')))
tools=list(filters(a('snapshot/rev-drivers')+gg('access')))
# For a fixed Y,Z footprint the X shadow changes only at strip endpoints.
# At an endpoint strict intersections are a subset of the adjacent open cell.
# Coincident contact is permitted for this optimistic envelope test.
def test(scene,w,h):
 def sample(lo,hi,i,d):
  return {lo,hi-d}|{t for q in scene for t in (q[i]-d,q[i+3])if lo<=t<=hi-d}
 yy=sample(-158,158,1,w); zz=sample(35,195,2,h)
 best=(0,)
 for y,z in product(yy,zz):
  edge=-270
  for x,u,v,X,U,V,key in scene:
   if u>=y+w-1e-7 or U<=y+1e-7 or v>=z+h-1e-7 or V<=z+1e-7:continue
   if x-edge>best[0]:best=(x-edge,edge,y,z)
   edge=max(edge,X)
   if edge>=270:break
  if 270-edge>best[0]:best=(270-edge,edge,y,z)
 return [round(x,6)for x in best]
for name,scene in [('retained',rig),('wrenches reserved',sorted(rig+tools))]:
 for x,y,z in [(252,87,87),(87,252,87),(262,97,97),(97,262,97),(282,166,74),(166,282,74)]:
  best=test(scene,y,z)
  print(name,'target',x,y,z,'largest X span and witness XYZ',best)
  assert best[0]<x
for r in a('tables/g46_energy'):
 if r['n']!='1'or r['growth']!='3'or r['OC'] not in ('42','52')or r['route']not in('survey','mixed3','mixed4'):continue
 u,d=float(r['upper_Ah']),float(r['drive_Ah'])
 print(r['mode'],r['route'],r['OC'],'sum independent Ah, nominal Ah at 0.60 each supply',round(u+d,4),round(u/.6,3),round(d/.6,3))

