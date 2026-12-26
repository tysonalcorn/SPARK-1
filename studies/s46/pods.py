# SPDX-License-Identifier: MIT
"""Integral wheel returns. Two captive retainer axes per side panel stay the same."""
from common import *
def box(x,y,z,X,Y,Z):
 return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def xz(p,y,Y):
 return cq.Workplane('XZ',origin=(0,Y,0)).polyline(p).close().extrude(Y-y).val()
def vent(x,X,y,Y,z,r):
 return box(x,y,z-r,X,Y,z+r).fuse(*[cq.Solid.makeCylinder(r,X-x,(x,t,z),(1,0,0))for t in (y,Y)])
def returned(k,d):
 nose='nose'in k
 pos='_L_'in k
 if not pos:d=d.mirror('XZ')
 if nose:
  p=[(302.38,171.8),(297.54,131.22),(280.55,80.26),(259.2,61.3)]
  limit=(252,310)
  holes=[(192,245,97,3.3),(188,250,111,3.3),(188,250,125,3.3),(192,245,139,3.3)]
  inner=[(257.8,63.7),(278.1,81.9),(294.8,131.82),(299.6,171.8)]
 else:
  a=[(-244.2,171.8),(-260,162),(-272,149),(-278,132),(-282,98),(-282,68),(-277,53),(-261,43),(-231,43),(-211,61),(-211,70),(-236,70),(-236,156)]
  d=d.fuse(xz(a,269.5,272.5)).clean()
  p=[(-244.9,170.8),(-259.7,161.55),(-271.56,148.66),(-277.51,131.81),(-281.48,97.7),(-281.48,68.2),(-278.1,58.1)]
  inner=[(-275.6,59.3),(-278.68,68.72),(-278.68,97.53),(-274.78,131.17),(-269.12,147.19),(-257.9,159.34),(-243.45,168.43)]
  limit=(-286,-243)
  holes=[(193,245,72,3.1),(189,249,86,3.1),(189,249,100,3.1),(193,245,114,3.1)]
 skin=xz(p+inner,177.5,270.5)
 skin=skin.cut(*[vent(*limit,*spec)for spec in holes])
 q=d.fuse(skin).clean()
 assert q.isValid() and len(q.Solids())==1,(k,q.isValid(),len(q.Solids()))
 return q if pos else q.mirror('XZ')
def generate(A):
 return {k:returned(k,A[k])for k in ['W9_'+s+'_'+a+'_door' for s in 'LR'for a in ('nose','tail')]}
if __name__=='__main__':
 A={k:v for k,v in load(Path("parts/carried.zip").read_bytes()).items() if bbox(v)[2]<=224}
 N=generate(A)
 for k,q in N.items():print(k,bbox(q),round(.00127*(q.Volume()-A[k].Volume()),3),flush=True)
 save(Path('parts/pods.zip'),N)
 bad=verify(A|N,N,'pods-check')
 print('hits',bad[:15])
 m=[]
 for k,p in N.items():
  for a,b in A.items():
   if a.startswith(k[3]+('fore' if 'nose'in k else 'aft')) or (a.startswith('P9_') and a.endswith('_rail') and a[3]==k[3]):
    m.append([k,a,p.distance(b)])
 wr('separation','body partner distance_mm',m)
 print(sorted(m,key=lambda v:v[-1])[:8])
