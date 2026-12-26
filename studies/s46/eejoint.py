# SPDX-License-Identifier: MIT
"""Use ONLY the 16 electrical shapes in EE47-D. Its older aft caps are absent."""
from common import *
P=Path('split')
ee=frozen('SPARK-1-EE47-review.zip','cb3734baf25949587e046c03c0b27e0b5b336dd5626fc36b0fca8c5243dd5e6a')
base='hardware/electrical/ee47/'
eeitems=read(ee.read(base+'tables/D_layout.csv'))
step=P/'electrical-step.tmp'
step.write_bytes(ee.read(base+'cad/D-overlay.step'))
solids=cq.importers.importStep(str(step)).val().Solids()
step.unlink()
W={}
for r,v in zip(eeitems,solids,strict=True):
 assert v.isValid()and abs(v.Volume()-float(r['volume']))<.1
 if '_cover' not in r['key']:W[r['key']]=v
assert len(W)==16
A=load((P/'S46-split.zip').read_bytes())
for k in ['L_space','R_space']:del A[k]
assert not set(A)&set(W)
U=A|W
hit=verify(U,W,'electrical')
print('as seated',hit[:5])
save(P/'electrical-alternate.zip',U)
cq.exporters.export(cq.Compound.makeCompound(list(W.values())),str(P/'electrical.step'))
new=cq.importers.importStep(str(P/'electrical.step')).val().Solids()
assert len(new)==16
wr('electrical-map','ordinal id volume_mm3',[[i,k,s.Volume()]for i,(k,s) in enumerate(zip(W,new)) if s.isValid() and abs(s.Volume()-W[k].Volume())<.1])
r=[]
B={k:bbox(v)for k,v in U.items()}
def test(code,k,v,obs,d,n=0):
 a=bbox(v);fails=[]
 for j in obs:
  if not near(a,B[j]):continue
  n+=1
  w=common(v,U[j])
  if w>1e-4:fails.append(j+'='+str(round(w,4)))
 r.append([code,k,d,n,len(fails),' '.join(fails)])
for s,l in [(1,'L'),(-1,'R')]:
 def blk(x,y,z,X,Y,Z):
  t=cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
  return t if s==1 else t.mirror('XZ')
 test('rear_access',l+'mates',blk(-388,87,228,-173,148,264),set(U)-{l+'mates'},0)
 test('axial_demate',l+'mates',blk(-204,51,237,-176,94,255),U,0)
 for y in [-2,-1,0,1,2]:
  for z in [-2,0,2]:
   test('loom offset excluding its end connector',l+'loom',W[l+'loom'].translate((0,s*y,z)),set(U)-{l+'loom',l+'mates'},f'{y}/{z}')
 for k in W:
  if k.startswith(l):
   for d in [1,3,6,12,24,48,96,160,240,350]:
    test('cover draw relative to electrical',k,W[k].translate((0,-s*d,0)),[i for i in A if i.startswith('W9_'+l+'_') and ('_crown' in i or '_sweep'in i or '_flash'in i)],d)
wr('electrical-check','stage id delta_mm neighbours hits mm3',r)
print('checks',len(r),[i for i in r if i[4]][:4])

