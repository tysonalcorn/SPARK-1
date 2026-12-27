# SPDX-License-Identifier: MIT
"""Additional G63 native check. Input is the exact project G63 source ZIP, never distributed here.
Output is projected station limits in mm for straight passages. Requires CadQuery 2.7.
"""
from hashlib import sha256
from zipfile import ZipFile
from io import BytesIO, StringIO
from math import radians, sin, cos
from pathlib import Path
import csv,sys
import cadquery as cq
data=Path(sys.argv[1]).read_bytes()
assert sha256(data).hexdigest()=='f31ddb240b357b4e84af7181fad25b80cd274c3cc004644c303fc3a7789a23a8'
with ZipFile(BytesIO(data)) as z:
 root='studies/g63/results/'
 native=z.read(root+'G63.zip')
 def table(k):return list(csv.DictReader(StringIO(z.read(root+k+'.csv').decode())))
 listed={r['id']:tuple(map(float,r['bounds'].split())) for r in table('G63')}
 omit={r['id'] for r in table('work')}
with ZipFile(BytesIO(native)) as z:
 names=z.read('order.txt').decode().splitlines()
 solids=cq.Shape.importBrep(BytesIO(z.read('assembly.brep'))).Solids()
s=dict(zip(names,solids,strict=True))
assert len(names)==len(listed)==len(s)==2392 and set(s)==set(listed) and len(omit)==12 and omit<=s.keys()
for k,obj in s.items():
 b=obj.BoundingBox()
 assert max(abs(u-v) for u,v in zip(listed[k],(b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)))<0.001,k
print('degree,right_min,left_max,right_id,left_id,arm_slice,other_slice,arm_part,other_part')
for a in (-90,-45,-10,-5,-2,0,2,5,10,45,90):
 sn,cs=sin(radians(a)),cos(radians(a))
 def limit(sign,band=False):
  def bound(k):
   x,y,z,X,Y,Z=listed[k]
   return max(sign*sn*x,sign*sn*X)+max(sign*cs*y,sign*cs*Y)
  peak=-1e6
  for k in sorted(set(names)-omit,key=lambda k:(-bound(k),k)):
   if band and (listed[k][2]>925 or listed[k][5]<905):continue
   if bound(k)+.002<peak:break
   b=s[k].rotate((0,0,0),(0,0,1),a).BoundingBox()
   value=b.ymax if sign>0 else -b.ymin
   if value>peak+1e-6:peak,win=value,k
  return round(sign*peak,5),win
 lo,li=limit(-1);hi,ri=limit(1)
 blo,bli=limit(-1,True);bhi,bri=limit(1,True)
 print(a,lo,hi,li,ri,blo,bhi,bli,bri,sep=',')
