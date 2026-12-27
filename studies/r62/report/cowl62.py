# SPDX-License-Identifier: MIT
"""Offline S57 and C38 overlap by shared host. Fitted head brake variant excluded."""
from pathlib import Path
import sys,csv,io,zipfile,hashlib,math
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
S,L=map(Path,sys.argv[1:])
def parts(p):
 with zipfile.ZipFile(p) as f:
  return dict(zip(f.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(f.read('assembly.brep'))).Solids(),strict=True))
host=(S/'in'/'M-C37K-study.zip').read_bytes()
assert host==(L/'M-C37K-study.zip').read_bytes()
print('Common reference',hashlib.sha256(host).hexdigest())
v=parts(S/'out'/'S57.zip')
a=parts(S/'out'/'interface.zip')
k=parts(L/'K38.zip')
c=dict(zip((L/'K38.txt').read_text().splitlines(),cq.importers.importStep(str(L/'K38.step')).val().Solids(),strict=True))
assert len(k)==8 and set(k)==set(c) and not set(c)&set(a)
for t in csv.DictReader((L/'delta38.csv').open()):
 n=t['part']
 assert c[n].isValid() and abs(k[n].Volume()-c[n].Volume())<.001
 assert abs(v[n].Volume()-float(t['old_mm3']))<.001 and abs(c[n].Volume()-float(t['new_mm3']))<.001
print('S57',len(v),'replace',len(c),'other edits',len(a),'signed Z gap to full edited set %.3f mm'%(min(t.BoundingBox().zmin for t in c.values())-max(t.BoundingBox().zmax for t in a.values())))
v.update(c)
assert {'H9_IR_privacy_disc','H9_IR_UB0234_OV2710','H9_Integral_antenna_cap'}<=set(v)
print('camera, privacy disc and mast identities present, LED bodies',sum(n.startswith('H9_GV_led_') for n in v))
for side,i in [('L',1),('R',0)]:
 p=c['Cowl37_front_'+side]
 b=v['S9_brow'+str(i)]
 def blocked(z):
  return sum(abs(o.Volume())for o in p.translate((.10,0,-z)).intersect(b).Solids())
 print('front',side,'at X+0.10: brow mm3 at -1.30/-2.00',*[round(blocked(z),6)for z in (1.3,2)])
 lo,hi=1.30,2.
 for _ in range(8):
  mid=(lo+hi)/2
  if blocked(mid)>1.e-4:hi=mid
  else:lo=mid
 print('0.0001 mm3 threshold, drop interval mm %.4f to %.4f'%(lo,hi))


checks=[]
for n,q in c.items():
 for label,t in a.items():
  b=q.BoundingBox();d=t.BoundingBox()
  if min(b.xmax-d.xmin,d.xmax-b.xmin,b.ymax-d.ymin,d.ymax-b.ymin,b.zmax-d.zmin,d.zmax-b.zmin)<=0:continue
  vol=sum(abs(u.Volume())for u in q.intersect(t).Solids())
  checks.append((n,label,round(vol,6)))
print('K38 vs S57 interface',len(a)*len(c),'pairs, narrowed',len(checks),'hits',[(n,t,u)for n,t,u in checks if u>.0001])
bb=[o.BoundingBox()for o in v.values()]
print('Envelope',*[round(max(getattr(t,j+'max')for t in bb)-min(getattr(t,j+'min')for t in bb),4)for j in 'xyz'])

t=list(csv.DictReader((L/'access38.csv').open()))
assert hashlib.sha256((L/'access38.csv').read_bytes()).hexdigest()=='be19739eb6b64540bedf8a8a2e286a08002836ab0fd912a4ae05bde4118f5126'
assert len(t)==40 and not any(int(a['blocks'])for a in t)
print('Straight cylinder surrogates',len(t),'at',len({r['part']for r in t}),'stations')

# Reconstruct cylinders from each installed button's own axes, no source geometry generator.
checksets=[(2.85,0,100),(2.2,1.65,78),(14,78,172),(3.35,1.75,84),(1.5,-2.70,12)]
keys=[(n,o) for n,o in v.items() if n.startswith('Button37_')]
assert len(keys)==8
subset={k:(o,o.BoundingBox()) for k,o in v.items() if o.BoundingBox().zmax>865 and o.BoundingBox().zmin<905}
bad=[];tests=0
for n,o in keys:
 b=o.BoundingBox()
 sign=1 if 'front' in n else -1
 x=b.xmax-1.65 if sign>0 else b.xmin+1.65
 y=(b.ymin+b.ymax)/2;z=(b.zmin+b.zmax)/2
 for idx,(r,start,end) in enumerate(checksets):
  path=cq.Solid.makeCylinder(r,end-start,(x+sign*start,y,z),(sign,0,0))
  u=path.BoundingBox()
  for label,(a,d) in subset.items():
   if label==n or min(u.xmax-d.xmin,d.xmax-u.xmin,u.ymax-d.ymin,d.ymax-u.ymin,u.zmax-d.zmin,d.zmax-u.zmin)<-1.e-7:continue
   tests+=1
   v0=sum(abs(k.Volume())for k in path.intersect(a).Solids())
   if v0>1.e-4:bad.append((n,idx,label,round(v0,5)))
print('S57-C38 assembled tool paths',len(keys)*len(checksets),'pairs tested',tests,'hits',bad)
