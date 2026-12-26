"""New comparisons between EE44 and the actual L22 archive. Axial paths are extruded boxes."""
from body import *
G={r['id']:r['group'] for r in tab('s43-zones')}
lots={r['id']:r['lot']for r in tab('s44-final')}
rows=[]
def gauge(label,group,x,y,z,dx,dy,dz):
 q=cq.Solid.makeBox(dx,dy,dz,(x-dx/2,y-dy/2,z))
 hits=collections.Counter()
 for k,v in obs.items():
  b=B[k]
  if any(lo>=hi-1e-6 for lo,hi in [(b.xmin,x+dx/2),(x-dx/2,b.xmax),(b.ymin,y+dy/2),(y-dy/2,b.ymax),(b.zmin,z+dz),(z,b.zmax)]):continue
  s=q.intersect(v)
  V=sum(abs(t.Volume()) for t in s.Solids())
  if V>1e-5:
   cat=lots.get(k,G.get(k,'other'))
   hits[cat]+=1
   rows.append(dict(assembly=label,probe=group,member=k,category=cat,mm3=round(V,6)))
 print(label,len(obs),group,sum(hits.values()),dict(hits))
 return sum(hits.values())
for name in ('L21-integration','joint'):
 d=parts(name);print(name,len(d))
 obs={k:v for k,v in d.items() if G.get(k) not in ('02-carriers','03-battery')and lots.get(k,'finish')=='finish'}
 B={k:s.BoundingBox()for k,s in obs.items()}
 gauge(name,'EE44 seat',-71.5,44,376,191,320,164)
 n=gauge(name,'EE44 withdrawal',-321.5,44,376,691,320,164)
 if name=='L21-integration':assert n==57
 if name=='joint':
  for pk,z,x,y,h in (('N40',447,300,171,144),('B60',450,300,175,150)):
   gauge(name,'raised '+pk+' bare',50,0,z-h/2,x,y,h)
   gauge(name,'raised '+pk+' forward bare',300,0,z-h/2,x+500,y,h)
  gauge(name,'OEM envelope only',0,0,0,465,545,365)
  addons={k:v for k,v in d.items() if lots.get(k) not in ('finish',None)}
  print('additional S44 low parts',len(addons))
  obs=addons; B={k:s.BoundingBox()for k,s in obs.items()}
  gauge(name,'low assembly against OEM envelope',0,0,0,465,545,365)
  gauge(name,'low assembly against EE44 seat',-71.5,44,376,191,320,164)
  gauge(name,'low assembly against EE44 withdrawal',-321.5,44,376,691,320,164)
  m=sum(float(r['g']) for r in tab('s44-final') if r['id']in addons and r['id']!='B60_volume')/1000
  print('If translated with pack, other mass kg',m,'extra kg-m and needed cut (kg at 940 mm)',[(z,m*(z-322.5)/1000,m*(z-322.5)/640)for z in (447,450)])
put('battery-conflicts',rows)
