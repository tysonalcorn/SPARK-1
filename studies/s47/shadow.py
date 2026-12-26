# SPDX-License-Identifier: MIT
from common import *
D=load(Path("parts/wire-before.zip").read_bytes())
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin,gp_Dir,gp_Pnt
from OCP.BRepTools import BRepTools
lead=D['S25_line']

probes=[]
for f in lead.Faces():
 s=BRepAdaptor_Surface(f.wrapped)
 u,U,v,V=BRepTools.UVBounds_s(f.wrapped)
 if f.geomType()=='TORUS':
  t=s.Torus()
  L=(U-u)*t.MajorRadius()
  def pt(t):
   r=u+t*(U-u)
   a=s.Value(r,0); b=s.Value(r,math.pi)
   return gp_Pnt(*[(x+y)/2 for x,y in zip(a.Coord(),b.Coord())])
 elif f.geomType()=='CYLINDER':
  L=V-v
  def pt(t):
   r=v+t*(V-v)
   a=s.Value(0,r); b=s.Value(math.pi,r)
   return gp_Pnt(*[(x+y)/2 for x,y in zip(a.Coord(),b.Coord())])
 else:continue
 n=math.ceil(L*2)
 for i in range(n):probes.append((pt((i+.5)/n),L/n))
print('probes',len(probes),sum(y for x,y in probes))
assert abs(sum(y for x,y in probes)-873)<.01

result=[]
for k in ['before','after']:
 file=Path('parts/wire-'+k+'.zip')
 if not file.exists():continue
 P=load(file.read_bytes())
 Q=[v for n,v in P.items() if n!='S25_line']
 alg=IntCurvesFace_ShapeIntersector()
 alg.Load(cq.Compound.makeCompound(Q).wrapped,1e-6)
 for name,d in [('side',(0,-1,0)),('studio',(1,-.78,.245)),('front',(1,0,0))]:
  count=0;dist=0;bad=[]
  for x,y in probes:
   alg.Perform(gp_Lin(x,gp_Dir(*d)),0,2000)
   if alg.NbPnt():count+=1;dist+=y
   else:bad.append(x.Coord())
  result.append([k,name,*d,len(probes),count,round(dist,3),round(873-dist,3)])
  print(result[-1],list(tuple(round(i)for i in p)for p in bad[::55])[:12])
wr('shadow','rev view ex ey ez probes eclipsed covered_mm exposed_mm',result)

