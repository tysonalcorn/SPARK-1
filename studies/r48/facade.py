"""Reference L22 exterior, colour partitions and cover access. No print or release."""
from body import *
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
import tempfile
def vol(q):
 a=GProp_GProps()
 BRepGProp.VolumeProperties_s(q.wrapped,a,1e-8)
 return a.Mass()
p=parts('finish')
with tempfile.NamedTemporaryFile(suffix='.step')as fp:
 fp.write(L.read('finish.step'));fp.flush()
 step=cq.importers.importStep(fp.name).val().Solids()
 print('Finish zones',len(p),'STEP',len(step),'invalid',(sum(not q.isValid() for q in p.values()),sum(not q.isValid() for q in step)))
 print('max sorted volume discrepancy STEP vs BREP',max(abs(x-y)for x,y in zip(sorted(map(vol,p.values())),sorted(map(vol,step)),strict=True)))
j=parts('joint')
m=collections.Counter()
for key,q in p.items():m[key.split('__')[0]]+=vol(q)
assert len(m)==20
print('finish volumes max delta mm^3',max((abs(x-vol(j[k])),k)for k,x in m.items()))
print('area mm2',A:=sum(j[k].Area()for k in m),'film g upper',A*.05*.00125)
print('caster/tool gauge IDs',[k for k in j if k.split('-')[0]in '1654 1704 1786 1790 1794 1798 1788 1792 1796 1800'.split()])
for n in ('trim_tray','trim_forearm','cowl_-1','cowl_1'):
 b=j[n].BoundingBox()
 print(n,'mm',*[round(x,3)for x in (b.xlen,b.ylen,b.zlen)])
print('g extra relief',.00127*sum(j[k].Volume()-float(r['volume']) for r in tab('s44-new')if (k:=r['id'])in ('cowl_-1','cowl_1')))
def box(s):
 b=s.BoundingBox()
 return [(b.xmin,b.xmax),(b.ymin,b.ymax),(b.zmin,b.zmax)]
B={k:box(s)for k,s in j.items()}
def overlay(q,k):
 return all(min(v,w)>max(x,y)+1e-6 for (x,v),(y,w) in zip(box(q),B[k]))
def targets(q,omit):
 return [k for k in B if k not in omit and overlay(q,k)]
res=[]
def screen(q,skip,mode,tag,dx,dy):
 near=targets(q,skip);hits=[]
 for k in near:
  z=q.intersect(j[k])
  if z.Solids()and (v:=z.Volume())>1e-5:hits.append(k+' '+str(round(v,5)))
 res.append(dict(id=tag,mode=mode,dx=dx,dy=dy,narrow=len(near),hit_mm3=' | '.join(hits)))
 if hits:print(res[-1])
for s in (-1,1):
 k=f'cowl_{s}'
 for z in (259,374):
  key=f'cowl_M4x55_{s}_{z}'
  screen(cq.Solid.makeCylinder(8,150,(273,65*s,z),(1,0,0)),{key},'driver',key,0,0)
 for dx in (0,1,2,5,10,15,20,30,45,65,90,125,150,180,220):
  screen(j[k].translate((dx,0,0)),{k,*(f'cowl_M4x55_{s}_{z}'for z in (259,374))},'one half',k,dx,0)
 for dy in (.2,.4,.41,.55,1.1):
  screen(j[k].translate((0,-dy*s,0)),{k},'shank and seam shift',k,0,-dy*s)
print('Cases',len(res),'narrow',sum(r['narrow']for r in res))
put('facade',res)
