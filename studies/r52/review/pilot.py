"""P-only substitution referenced by G48, challenge tolerance and section model."""
from join import g,c,bb,rows,vol
from math import hypot,sqrt,pi
import numpy as np
def part(f):
 t=g/(f+'.step')
 b=c.importers.importStep(str(t)).val().Solids() if t.exists() else c.Shape.importBrep(str(g/(f+'.brep'))).Solids()
 d={}
 for r in rows(g/(f+'.csv')):
  q=np.array(list(map(float,r['bounds'].split())))
  a=min(b,key=lambda s:np.linalg.norm(q-np.array(bb(s))))
  assert np.allclose(q,bb(a),atol=.0001)
  d[r['id']]=a;b.remove(a)
 assert not b
 return d
P=part('pilot');K=part('keeper')
print('Valid P solids and mass delta kg',sum(v.isValid()for v in P.values()),sum(v.Volume()-K[k].Volume()for k,v in P.items())*.00000785)
for t in 'LR':
 k=t+'backup_'
 for d in [0,.10,.11,.149,.16,.21]:
  reg=P[k+'plate'].translate((d,0,0))
  offset=lambda v:v.translate((-d,0,0))
  print('Pilot dx, interference at cheek, fixed stub, opposite shifted stub, moving M6 to cheek & moving M12/plate',t,d,*[round(vol(reg,q),6)for q in (K[t+'wall'],P[k+'stub'],offset(P[k+'stub']))],round(vol(offset(K[k+'M6_22']),K[t+'wall']),6),round(vol(offset(P[k+'inboard']),reg),6))
# Simplified width 40 as in source. Include variable boss chord and central opening in each section. 
# Force as central point or distribution projected from an annular head. Same simply supported span.
# Compare free bending sections and omit tip credit, corner stress, preload spread and separation.
P0=12000+1.5*1670*99/20
X=np.linspace(0,13.15,13151)
chord=lambda r:2*np.sqrt(np.maximum(r*r-X*X,0))
for d in (0.,.1,.5,.75,1.):
 w0=40-chord(6.6)
 w1=(chord(13)-chord(6.6))*d
 h0=6;h1=9.7
 A=w0*h0;B=w1*h1
 y=(3*A+10.85*B)/(A+B)
 I=A*(3+(y-3)**2)+B*(h1**2/12+(y-10.85)**2)
 lever=np.maximum(y,np.where(w1>0,15.7,6)-y)
 q=(chord(9)-chord(6.6));load=q.copy()
 load[[0,-1]]*=.5;load*=.5*P0/load.sum()
 # Simple-support right half beam. At root, subtract pointwise influence from pressure under head footprint.
 m=P0*.5*(13.15-X)
 a=m-(np.cumsum((load*X)[::-1])[::-1]-X*np.cumsum(load[::-1])[::-1])
 for case,M in [('point',m),('uniform-head',a)]:
  sig=lever*M/I
  idx=np.argmax(sig)
  vm=hypot(sig[idx],sqrt(3)*P0/(pi*26*6))
  print('eff width share, case, max x, MPa, required yield at factor 2',d,case,round(X[idx],3),round(vm,1),round(2*vm,1))

