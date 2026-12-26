"""Independent checks on archived solids and equilibrium. No strength qualification."""
from packet import *
import numpy as np,cadquery as cq
from itertools import product
cq.Shape._bool_op.__defaults__=(False,)
fx=unpack(z.read('studies/s39/results/Fixture39.zip'))
parts={r['id']:r for r in tab('parts',True)}
p=dict(zip(parts,cq.Shape.importBrep(io.BytesIO(fx.read('assembly.brep'))).Solids(),strict=True))
assert len(p)==331
def ov(a,b):return sum(abs(c.Volume())for c in a.intersect(b).Solids())
def vec(s):return np.fromstring(s,sep=' ')
def cyl(x,y,z,r,height):return cq.Solid.makeCylinder(r,height,(x,y,z))
def report(*s):print(*s,flush=True)
weights=[]
for k,b in p.items():
 row=parts[k]
 assert abs(b.Volume()*.001-float(row['cm3']))<.0001
 if row['solid_g']=='unknown':
  assert k=='C39_ctrl'
  continue
 w=b.Volume()*float(row['density_g_cm3'])*1e-6
 assert abs(float(row['solid_g'])-1000*w)<.001
 weights.append((row['group'],np.array([1,*b.Center().toTuple()])*w))
def state(s,plane):
 dead=sum(v for k,v in weights if not(plane=='posts' and k=='base')and(s!='frame'or k in ('base','frame','bracket')))
 if s=='dummy2':dead+=np.array([2,-39,10,964])
 return dead
def rx(a,b,missing,d):
 # Three independent contacts. Solve using row/column force sums.
 x,y=missing
 W,Qx,Qy=d
 return np.array([-0.5*(Qx/x+Qy/y) if u!=x and v!=y else .5*(W+(Qx/x if u==x else Qy/y)) for u,v in product((-a,a),(-b,b)) if (u,v)!=(x,y)])
G=9.80665
for plane,a,b,Z in [('bench',130,130,175.3),('posts',62,125,208)]:
 for s in ('frame','torso','dummy2'):
  dead=state(s,plane)
  Dp=dead[:3]*G
  rr=[]
  for r in tab('support'):
   if r['state']!=s or r['plane']!=plane:continue
   F=vec(r['force_xy_N'])
   assert abs(np.linalg.norm(F)-100)<.0001
   v=rx(a,b,vec(r['missing_xy']),Dp+np.r_[0,F]*(865-Z))
   assert max(abs(v-vec(r['all_reactions_N'])))<.0001
   assert abs(dead[0]-float(r['mass_kg']))<.00001
   rr.append(v)
  assert len(rr)==12
  report(plane,s,'kg CG',dead[0],dead[1:]/dead[0],'uplift N',-np.min(rr),'tip N',Dp[0]*(150-max(abs(dead[1:3]))/dead[0])/(865-Z) if plane=='bench' else '-')
 peak=[];full=[]
 for r in tab('head-challenge'):
  if r['plane']!=plane:continue
  F=G*4.5*5.5
  q=np.sign(np.r_[float(r['added_vertical_N']),vec(r['moments_Nm'])])*F*[1,1105-Z,1105-Z]
  m=vec(r['missing'])
  v=rx(a,b,m,q)
  assert max(abs(v-vec(r['reactions_N'])))<.00001
  peak.append(v);full.append(rx(a,b,m,q+Dp))
 assert len(peak)==32
 report(plane,'per-axis detached peak',np.abs(peak).max(),'with dummy dead load',np.abs(full).max())
# Force corresponding to loss of left-front post and pull at surviving right-front corner
P=np.array([[-62,-125],[62,-125],[62,125]],float)
f=100*np.array([-125.,62.])/np.hypot(125,62)
Q=P-P.mean(axis=0)
yaw=Q[-1]@np.array([f[1],-f[0]])
loads=f/3+np.stack([-Q[:,1],Q[:,0]],axis=1)*yaw/(Q*Q).sum()
report('eccentric pull N',f,'yaw Nm',yaw*.001,'equal-stiffness shear N',np.linalg.norm(loads,axis=1),'same-X-row loss Nm',(.001*(65700+62*Dp[0]-Dp[1])))
# Sample bearing footprint by planar common faces
def flat(b,Z):return [face for face in b.Faces() if abs(face.Center().z-Z)<1e-5 and face.BoundingBox().zlen<1e-5]
def area(s,t,Z):
 return sum(x.intersect(y).Area() for x in flat(s,Z) for y in flat(t,Z))
report('post to skid mm2',area(p['post-1_-1'],p['skid-1'],208),'under M5 mm2',area(p['floor_M5_-1_-1'],p['bench_plate'],182))
# Orientation, captivity and tool witnesses
for a in (.4,.5):
 c=0;cl=[]
 for row in tab('stations',True):
  x,y,z1=[float(row[k])for k in ('x','y','z')]
  key=row['id'][4:]
  post=p['post%d_%d'%(x/62,y/135)]
  for s in [-9,9]:
   bolt=p['spacer_M5_'+key+'_'+str(s)]
   v=bolt.rotate((x,y,z1),(x,y+1,z1),a).translate((.05,0,0))
   c+=ov(v,post)>1.e-6
  l=p['T9_'+key+'_clip'];h=p['T9_'+key+'_M3'].translate((0,np.sign(y)*(4.25 if a<.5 else 4.58),0))
  cl.append((l.distance(h),ov(l,h)))
 report('angle + bias',a,c,'of 32. clip min gap and number overlapped at separate travel',4.25 if a<.5 else 4.58,min(t[0]for t in cl),sum(t[1]>1.e-6 for t in cl))
panels=[p[k] for k,v in parts.items()if v['group']=='panel']
for radius in (11,16):
 tools=[cyl(x,y,188.01,radius,671.99)for x,y in product((-130,130),repeat=2)]
 report('anchor access diameter',radius*2,'min skin gaps mm',[round(min(t.distance(panel) for panel in panels),4)for t in tools],'intersecting panels per path',[sum(ov(t,panel)>1.e-5 for panel in panels)for t in tools])
nut=p['rib_218_-1_-1_rail_nut']
gauge=cq.Solid.makeBox(4.75,3,2,(-64.375,-100,226))
report('catalog dimension rectangular gauge gap, 0.1 drift overlap mm3',nut.distance(gauge),ov(nut.translate((0,.10,0)),gauge))
rib=p['rib_-1_218']
I=np.array(cq.Shape.matrixOfInertia(rib))[1,1]/460
report('rib area mm2, inferred I mm4, deflection multiplier',rib.Volume()/230,I,I/6826)
for y in (16,18):
 screw=cq.Solid.makeCylinder(2,10,(169,y,225),(1,0,0))
 report('separate saddle bore',y,'to tap envelope gap, common volume',screw.distance(cyl(175,21,215.5,1.5,14)),ov(screw,cyl(175,21,215.5,1.5,14)))
lots=tab('lots',True)
allids=[i for r in lots for i in r['ids'].split()]
report('lot IDs',len(allids),len(set(allids)),len(set(allids)&set(p)))
report('cut total',sum(int(r['installed_mm'])for r in tab('cuts',True)))
costs={r['id']:D(r['add_USD_ref'])for r in inventory if r['add_USD_ref']}
assert [costs[k]for k in ['R1','R2','R3','S4']]==[D('.0131')*5200,D('1.31')*28,D('.90')*56,D('.37')*36]
report('stock only',sum(costs.values()))

for u,v in [(1,1),(-1,-1),(1,-1),(-1,1)]:
 post=cyl(62*u,125*v,847,2.5,18)
 rib_c=cyl(62*u,78*v,844,3.4,22)
 report('L17 bore into unmodified post and rib mm3',u,v,ov(post,p[f'post{u}_{v}']),ov(rib_c,p[f'rib_{u}_855']))
for s in (-1,1):
 v=63*s
 # Independent nominal and enlarged gauges at the mounting plane.
 for d in [10,10.48,10.57]:
  rtip=418.9-(d-10)/2
  sh=cyl(-62,v,rtip,2.5,422-rtip)
  rcv=p['rib_-1_415']
  report('rear Ø seat, gap and common mm3',v,d,sh.distance(rcv),ov(sh,rcv))
 for d in [8.,8.8,8.96]:
  u=cq.Solid.makeCone(d/2,2,(d-4)/2,(28.4,v,427.4-(d-4)/2))
  ob=p[f'F39_lug{s}']
  report('outer lug Ø cone, gap and common mm3',v,d,u.distance(ob),ov(u,ob))
 for d in [10.,10.8,11.2]:
  u=cq.Solid.makeCone(d/2,2.5,(d-5)/2,(10.9-(d-5)/2,v,446),(1,0,0))
  ob=p['C39_ctrl']
  report('controller Ø cone, gap and common mm3',v,d,u.distance(ob),ov(u,ob))
assert len(lots)==22 and len(allids)==len(set(allids))==len(p)==len(set(allids)&set(p))
for r in lots:assert int(r['installed'])==len(r['ids'].split())
for r in tab('cuts',True):
 assert int(r['mm'])==sum(map(int,r['local_cuts'].split()))+int(r['kerf_mm'])+int(r['remaining_mm'])
assert sum(costs.values())==D('576.33')
print('all 331 bodies accounted once in 22 lots')
