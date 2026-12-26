"""R56 displacement witness and same-pose registration. Units mm and degrees."""
from pathlib import Path
from math import cos,sin,hypot,radians
from itertools import product
import cadquery as cq
p=Path('../S51/studies/s51/out')
parts=dict(zip((p/'sides.txt').read_text().splitlines(),cq.Shape.importBrep(str(p/'sides.brep')).Solids(),strict=True))
assert len(parts)==88
for pre,sign in [('QL_',1),('QR_',-1)]:
 w=parts[pre+'wall']
 for n in ['bridge','nutplate','strap0','strap1','heel','guide00','guide01','guide10','guide11']:
  a=parts[pre+n]
  d=.01*sign*(1 if n.startswith(('strap','nut')) else -1)
  def volume(s):return sum(abs(x.Volume()) for x in s.intersect(w).Solids())
  assert volume(a)<1e-5 and a.distance(w)<1e-5
  area=volume(a.translate((0,d,0)))/.01
  print(pre+n,'projected seat mm2',round(area,3))
  assert area>1
paired=[]
for angle,d in product([-.25,-.15,-.10,0,.10,.15,.25],[0,.05,.1,.15]):
 c=cos(radians(angle));s=sin(radians(angle))
 def e(x,z):return (d+(c-1)*x-s*z,d+(c-1)*z+s*x)
 a=[hypot(*e(-43.5,0)),abs(e(43.5,0)[1])]
 b=[abs(e(x,z)[0])for x,z in product([-62,62],[-27.5,27.5])]
 paired.append((angle,d,sum(v>.16 for v in a),sum(v>.20 for v in b)))
for j in (2,3):print(['heel','slot'][j-2],'lost stations',sum(v[j]for v in paired),'affected poses of 28',sum(bool(v[j])for v in paired))
print('either fails with errors shared',sum(bool(a or b)for _,_,a,b in paired),'of 28')
print('pure clock and pure translation misses',[(d,e)for d,e,a,b in paired if (not d or not e)and(a or b)])
