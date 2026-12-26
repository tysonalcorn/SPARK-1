# SPDX-License-Identifier: MIT
"""Parked return. CadQuery 2.7. Use python -B return46.py S45-draft.zip [G44.zip G45.zip]."""
from base import *
def skin(xz,y,t,r):
 s=cq.Workplane('XZ',origin=(0,y,0)).polyline(xz).close().extrude(t)
 if r:s=s.edges('|Y').fillet(r)
 return s.val()
def new(D):
 # Keep all four original bosses. Two independently withdrawable cheeks.
 P=D['S45_keel']
 rear=P.intersect(B(-230,-225,350,-40.7,-180,515))
 ear=P.intersect(B(-39.3,-225,350,-10,-180,515))
 # An open dorsal edge leaves the retrieval lead free to lift.
 cheek=skin([(-17,355),(103,355),(143,370),(143,404),(130,433),(92,449),(48,494),(24,507),(-17,507)],-303,2.6,10)
 # Two rounded corners retain a channel section, open at the top and bottom. Lower mouth wraps ahead of stationary loop.
 bridge=B(-17,-304,387,-14.4,-210,483)
 toe=cq.Workplane('YZ',origin=(140.4,0,0)).polyline([(-304,371),(-289,370),(-229,366),(-204,380),(-204,392),(-268,397),(-304,402)]).close().extrude(2.6).edges('|X').fillet(3).val()
 ret=ear.fuse(bridge).fuse(cheek).fuse(toe).clean()
 # Internal radii on the two returns.
 for x,L in [(-17,85),(143,20)]:
  for y,r in [(-303.0,3.0)]:
   xx=x if y<-305 else x+(2.6 if x<0 else -2.6)
   es=[e for e in ret.Edges() if abs(e.Center().x-xx)<.05 and abs(e.Center().y-y)<.05 and e.Length()>L]
   if es:ret=ret.fillet(r,es)
 # Finish rebates are recessed 0.60 mm. End breaks remain open for lead lift and tool clearance.
 for x,w in [(0,62),(68,7),(81,7)]:
  ret=ret.cut(skin([(x,406),(x+w,406),(x+w+7,423),(x+7,423)],-305,2,1.2))
 # Wrap along the existing M3-fastened trim, toe 2 mm clear of stringer.
 apron=skin([(188,433),(199,429),(242,429),(269,435),(269,454),(188,454)],-327,3,2)
 # Keep the S45 three slash holes and outline at the forward end.
 trim=D['trim_tray'].fuse(apron).clean()
 return {'S46_rear':rear,'S46_return':ret.clean(),'S46_apron':trim}
A=new(D)
old={k:D.pop(k) for k in ['S45_keel','trim_tray']}
E=D|A
for k,v in A.items():
 print(k,bb(v),v.isValid(),len(v.Solids()),v.Volume()*.00127,flush=True)
 assert v.isValid() and len(v.Solids())==1
print('delta',.00127*(sum(v.Volume() for v in A.values())-sum(v.Volume()for v in old.values())),flush=True)
sweep=[]
cache={k:bb(v) for k,v in E.items()}
def check(stage,k,s,T):
 box=bb(s)
 for j,t in T.items():
  if j==k or not near(box,cache[j] if j in cache else bb(t)):continue
  vol=sum(abs(g.Volume()) for g in s.intersect(t).Solids())
  sweep.append((stage,k,j,round(vol,6)))
  if vol>.0001:print('HIT',sweep[-1],flush=True)
for k,v in A.items():check('seated',k,v,E)
for i,(x,z) in enumerate([(-56,417),(-56,445),(-24,417),(-24,445)]):
 k='S45_M4x30_'+str(i)
 for tag,r,y in [('driver',3.6,-209),('head',3.5,-205),('shank',2,-175)]:check(tag,k,cyl(x,z,r,-500,y),E)
for i,y in zip([1847,1850,1853],[-308,-216,-140]):
 k=f'bezel_M3_{i}';check('tray driver',k,cq.Solid.makeCylinder(2.75,125,(345.1,y,445),(1,0,0)),E)
for k,v in A.items():
 trim=k=='S46_apron';omit='bezel_M3_' if trim else 'S45_M4x30_'
 for d in [.1,1,4,7,20,45,68,95,112,135,160,220]:
  omitlist=[omit+str(i) for i in ([1847,1850,1853] if trim else [0,1] if k=='S46_rear' else [2,3])]
  check('displace '+str(d),k,v.translate((d,0,0) if trim else (0,-d,0)),{j:u for j,u in E.items()if j not in omitlist})
print('lead distances',[(k,v.distance(D['1705-S25_line']))for k,v in A.items()],flush=True)
print('checks',len(sweep),flush=True)
if len(sys.argv)>2:
 for inp in sys.argv[2:]:
  G=zipfile.ZipFile(inp)
  for n in G.namelist():
   if n.endswith('.brep') and Path(n).name.startswith(('view_','revised_','dock_','holder_pair','tray_pair')):
    T=cq.Shape.importBrep(io.BytesIO(G.read(n))).Solids()
    ids=[r['id'] for r in csv.DictReader(io.StringIO(G.read(n[:-5]+'.csv').decode()))]
    for i,(j,t) in enumerate(zip(ids,T,strict=True)):
     if j=='trim_tray':
      assert abs(t.Volume()-42201.30194183)<.01
      print('retired precursor',n,j,i)
      continue
     check(Path(n).stem,j,t,A)
     if j in ['hi','lo'] and Path(n).stem in ['tray_pair','holder_pair']:
      dx=(8 if Path(n).stem=='tray_pair' else 5)*(1 if j=='hi' else -1)
      for dz in [0,10,23,38,46,60]:
       check(Path(n).stem+' open '+str(dz),j,t.translate((dx,0,dz)),A)
table('checks.csv','stage part against overlap_mm3',sweep)
table('signed.csv','part density_g_cm3 signed_g x y z',[(k,1.27,round(m*v.Volume()*.00127,5),*v.Center().toTuple()) for m,Q in [(-1,old),(1,A)]for k,v in Q.items()])
buf=io.BytesIO();cq.Compound.makeCompound(list(A.values())).exportBrep(buf)
with zipfile.ZipFile('return.zip','w',8) as z:
 z.writestr('order.txt','\n'.join(A)+'\n');z.writestr('assembly.brep',buf.getvalue())
Path('removed.txt').write_text('\n'.join(old)+'\n')
T=load('return.zip');assert all(t.isValid() and abs(A[k].Volume()-t.Volume())<.001 for k,t in T.items())
print('total',len(sweep),'hits',len([r for r in sweep if r[-1]>.0001]))
