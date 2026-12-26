# SPDX-License-Identifier: MIT
"""S46 service-only collar clevis gauges on G46 seated CAD. Dimensions in mm.
Run python3 -B pickup.py ../parts OUT with CadQuery 2.7.0.
Gauges quantify failure witnesses only. No powered, build or removal release.
"""
import csv,math,sys,io,hashlib,zipfile
from pathlib import Path
from itertools import product
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
src=Path(__file__).resolve().parent
out=Path(sys.argv[2])
out.mkdir(exist_ok=True,parents=True)
PINS={
'service.csv':'55cbe07607cba329262bd1d796dbb484b71f643a9df605f9a5ba8d7ec5213e34',
'service.brep':'131c8f6257e39e21c66260cae328a4d7011c1fa6fde6a429753464b0d2fe30d8',
'guard_mass.csv':'cd8cba0ed8ceb79ecc4fb484b13029c4cb7a99db35a0e6fab798b4ee27dfb567'}
def data(k):
 b=(src/k).read_bytes()
 assert hashlib.sha256(b).hexdigest()==PINS[k],k
 return b
def tab(k):return list(csv.DictReader(io.StringIO(data(k+'.csv').decode())))
def load(k):
 a=tab(k);g=cq.Compound.importBrep(io.BytesIO(data(k+'.brep'))).Solids()
 t=dict(zip([r['id']for r in a],g,strict=True));assert len(t)==len(a)
 return t
def save(n,L):
 with (out/(n+'.csv')).open('w',newline='')as f:
  w=csv.DictWriter(f,list(L[0])+['release'],lineterminator='\n');w.writeheader()
  for row in L:w.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in row.items()}|{'release':0})
 print(n,len(L),flush=True)
def bb(q):
 b=q.BoundingBox()
 return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def overlaps(a,b):return all(min(a[i+3],b[i+3])-max(a[i],b[i])>1e-6 for i in range(3))
def common(q,s):return sum(abs(u.Volume())for u in q.intersect(s).Solids())
def turn(s,a):return s.rotate((0,0,0),(0,0,1),a)
def angle(i,j):
 return (i//2)*180+(1 if i%2==0 else -1)*(24 if j==0 else 74)+(180 if i%2 else 0)
def rot(x,y,a):return complex(x,y)*complex(math.cos(math.radians(a)),math.sin(math.radians(a)))
def box(l,r,b,t,d,u):return cq.Solid.makeBox(r-l,t-b,u-d,(l,b,d))
def pin(l,r,R):return cq.Solid.makeCylinder(R,r-l,(160,l,z),(0,1,0))
def cx(l,r,y,h,R):return cq.Solid.makeCylinder(R,r-l,(l,y,h),(1,0,0))
z=923.65
def archive(k,h):
 raw=(Path(sys.argv[1])/(k+'.zip')).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==h,k
 with zipfile.ZipFile(io.BytesIO(raw))as pack:
  return dict(zip(pack.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(pack.read('assembly.brep'))).Solids(),strict=True))
G=archive('carried','108583c4f13abf53bfa72e78cb082298eb18e949491122c8158d1f2659d33fe6')
for i in range(4):del G[f'J24_door{i}']
G.update(archive('insert','96b5779e93a5812c6cf9cf7a68716c35451e6c460658a571148c2053fb597165'))
S=load('service');M=tab('guard_mass')
assert (len(G),len(S))==(2034,28)
bounds={k:bb(v) for k,v in G.items()}
def hit(q,obs,bd):
 u=bb(q);hits=[];ct=0
 for k,t in obs.items():
  if overlaps(u,bd[k]):
   ct+=1;a=common(q,t)
   if a>1e-5:hits.append((k,a))
 return ct,hits
def test(label,i,key,q,obs,bds,at=0):
 n,h=hit(q,obs,bds)
 checks.append(dict(stage=label,q=i,part=key,offset_mm=at,candidates=n,clashes=len(h),witnesses=' | '.join('%s %.5f mm3'%pair for pair in h)))
 return h
def bds(obs):return {k:bb(t) for k,t in obs.items()}
# In local coordinates the fork straddles a 3.6-thick eye. Pin radius 2 in radius 2.1 bore.
# Two fingers in double shear, head stop and an outboard transverse hole.
# The hole is a cross-retainer envelope only. No approved stop, guide or foundation.
f=box(154,181,-1.5,9.5,z-5,z+5).cut(box(153,167,1.65,6.35,z-6,z+6)).cut(pin(-3,12,2.15))
def keeper(z0,z1,R):return cq.Solid.makeCylinder(R,z1-z0,(160,11.5,z0))
p=pin(-2,13.5,2).fuse(pin(-3.8,-2,3.8)).cut(keeper(z-3,z+3,.75))
w=keeper(z-4,z+4,.65)
check_names={'fork':f,'pin':p,'cross_witness':w}
assert all(q.isValid() and len(q.Solids())==1 for q in check_names.values())
checks=[];torques=[];jams=[];clock=[];adverse=[];cad={}
for i in range(4):
 left=1 if i in (0,3)else -1
 prefix='Q%d_'%i
 # All other doors are installed, with no tabs. Both normal M4 bolts remain until supported.
 remain={k:t for k,t in G.items() if not k.startswith(prefix) and 890<bounds[k][5] and bounds[k][2]<1000}
 body={k:t for k,t in S.items() if k.startswith(prefix)}
 gear={prefix+str(j)+'_'+n:turn(t,angle(i,j)) for j in [0,1]for n,t in check_names.items()}
 cad.update(gear)
 panel=remain|body|gear
 bp=bds(panel)
 mA=[r for r in M if r['id'] in body]
 m=sum(float(r['g'])for r in mA)
 center=[sum(float(r['g'])*float(r[q])for r in mA)/m for q in 'xyz']
 # Continuous conservative sweeps of the unloaded fork in Q2, and before the shoulder is mounted.
 if i==2:
  A=angle(2,1)
  full={k:t for k,t in panel.items() if k not in ['Q2_1_fork','Q2_1_pin','Q2_1_cross_witness']}
  masks=('R9_','V25_prox','G28_R_','G28_S_','T8_U2_')
  staged={k:t for k,t in full.items()if not k.startswith(masks)}
  rows=[]
  for d in [12.5,13.5,16,20,25]:
   sweep=box(154,181+d,-1.5,9.5,z-5,z+5).cut(box(153,167,1.65,6.35,z-6,z+6))
   tangent=box(154+d,181+d,-261.5,9.5,z-5,z+5)
   for status,obs in [('installed',full),('before_shoulder_and_T8_U2',staged)]:
    for lane,volume in [('radial',sweep),('negative_tangent_260',tangent)]:
     n,h=hit(turn(volume,A),obs,bp)
     rows.append(dict(stage=status,lane=lane,setback_mm=d,close=n,hits=len(h),witnesses=' | '.join('%s %.5f mm3'%pair for pair in h)))
  save('lane',rows)
  if '--lane' in sys.argv:break
 if '--lane' in sys.argv:continue
 # Include engagement and bit access with the forks in place.
 for j in (0,1):
  a=angle(i,j)
  nh=prefix+str(j)+'_'
  here=nh+'tab'
  for nm in check_names:
   k=nh+nm
   test('seated',i,k,panel[k],{u:v for u,v in panel.items()if u!=k},bp)
  for k,a0,q,omit in [
    *[('fork',v,f.translate((v,0,0)),['fork','pin','cross_witness'])for v in [1,3,5,8,12,14,16,21,25]],
    ('pin_sweep',25,pin(-27,13.5,2).fuse(pin(-28.8,-2,3.8)),['pin','cross_witness']),
    ('keeper_approach',20,keeper(z-4,z+24,.65),['cross_witness'])]:
   test('engage',i,nh+k,turn(q,a),{u:t for u,t in panel.items()if u not in [nh+r for r in omit]},bp,a0)
  # The transverse pin can be installed only at a sufficiently indexed screw angle.
  L=turn(body[here],-a)
  for phi in [0,.5,1,2,3,3.5,4,5,10,30,60,90]:
   t=L.rotate((139,4,z),(159,4,z),phi)
   clock.append(dict(q=i,eye=j,deg=phi,axial_phase_mm=phi*.70/360,pin_collision_mm3=common(t,p),fork_collision_mm3=common(t,f)))
  # A single seated screw holds each backing strip during the blank-to-tab exchange.
  # The circular screw without positive key gives one free azimuth in the no-friction model.
  strip=turn(body[nh+'strip'],-a)
  shell=turn(body[prefix+'shell'],-a)
  bolt=turn(body[nh+'lock'],-a)
  for phi in [0,.5,1,2,2.2,3,4]:
   q=strip.rotate((138,-4,z),(140,-4,z),phi)
   m2=16*math.sin(math.radians(phi)/2)
   jams.append(dict(q=i,eye=j,roll_deg=phi,backing_shift_mm=m2,through_margin_mm=.30-m2,strip_wall_mm3=common(q,shell),strip_screw_mm3=common(q,bolt),eye_straight_into_strip_mm3=common(q,L)))
  anchor=rot(160,4,a);u=rot(1,0,a);v=u*1j
  arm=((complex(center[0],center[1])-anchor)/u).real
  torques.append(dict(q=i,only_eye=j,grams=m,cx=center[0],cy=center[1],cz=center[2],signed_lever_mm=arm,force_N=m*.00980665,unopposed_static_Nmm=abs(arm)*m*.00980665))
  # Rotation under gravity about the only nominal pin, with the other eye unrestrained.
  # In the 1g direction, a negative arm produces negative rotation.
  fixed={k:t for k,t in remain.items() if k not in [f'J24_M4_{i}_2',f'J24_M4_{i}_3']}
  for phi in [.15,.35,.5,.75,1]:
   d=body[prefix+'shell'].rotate((anchor.real,anchor.imag,z),(anchor.real+v.real,anchor.imag+v.imag,z),math.copysign(phi,arm))
   n,h=hit(d,fixed,bp)
   adverse.append(dict(q=i,eye=j,fall_deg=phi,close=n,contacts=len(h),against=' | '.join('%s %.5f mm3'%pair for pair in h)))
  # Keep grip and pawl clear of an actual forearm or shoulder, even where excluded by a narrow region.
  axis=math.degrees(math.atan2([111,111,-111,-111][i],[76,-76,-76,76][i]))
  y=[-6,6][j];name=f'J24_M4_{i}_{j+2}'
  for nm,r,start,end in [('withdraw',3.8,145.1,176.1),('bit',3,149.1,314.1),('handle',12,314.1,389.1)]:
   test(nm,i,name,turn(cx(start,end,y,923.8,r),axis),{u:t for u,t in panel.items()if u!=name},bp)
 # After the two fasteners on this door are out. Pin/fork witnesses move together.
 off={k:t for k,t in remain.items()if k not in [f'J24_M4_{i}_2',f'J24_M4_{i}_3']}
 for n in [0,.5,2,5,10,25,50,85,150,250,390]:
  for k,t in (body|gear).items():
   test('out',i,k,t.translate((left*n,0,0)),off,bp,n)
 print('sector',i,'complete',flush=True)
 save('fit',checks);save('clock',clock);save('backing',jams);save('loss',torques);save('pivot',adverse)
if "--lane" in sys.argv:sys.exit()
U=cq.Compound.makeCompound(list(cad.values()));U.exportStep(str(out/'gauges.step'))
V=cq.importers.importStep(str(out/'gauges.step')).val().Solids()
assert len(V)==len(cad)==24 and all(q.isValid() for q in V)
save('gauges',[dict(id=k,mm3=q.Volume(),step_mm3=v.Volume(),scope='detached gauge') for (k,q),v in zip(cad.items(),V,strict=True)])
