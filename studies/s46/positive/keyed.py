# SPDX-License-Identifier: MIT
"""Q2 inner keyed seat. Compare only. Run python3 -B keyed.py ../collar . ../results/S46-full.zip"""
from pathlib import Path
import csv,math,sys,hashlib,io
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
src,out=map(Path,sys.argv[1:3])
out.mkdir(exist_ok=True,parents=True)
def save(k,rows):
 with (out/(k+'.csv')).open('w',newline='') as f:
  w=csv.DictWriter(f,list(rows[0])+['release'],lineterminator='\n');w.writeheader()
  for row in rows:w.writerow({k:round(x,8) if isinstance(x,float) else x for k,x in row.items()}|{'release':0})
 print(k,len(rows),flush=True)
def fetch(f,h):
 b=(src/f).read_bytes()
 assert hashlib.sha256(b).hexdigest()==h
 return b
order=[x['id']for x in csv.DictReader(io.StringIO(fetch('service.csv','55cbe07607cba329262bd1d796dbb484b71f643a9df605f9a5ba8d7ec5213e34').decode()))]
geo=cq.Shape.importBrep(io.BytesIO(fetch('service.brep','131c8f6257e39e21c66260cae328a4d7011c1fa6fde6a429753464b0d2fe30d8')))
def rz(s,a):return s.rotate((0,0,0),(0,0,1),a)
g={k:rz(v,-254) for k,v in zip(order,geo.Solids(),strict=True)if k.startswith('Q2_')}
z=923.65
def bx(x,X,y,Y,h,H):return cq.Solid.makeBox(X-x,Y-y,H-h,(x,y,z+h))
def cx(x,X,y,r):return cq.Solid.makeCylinder(r,X-x,(x,y,z),(1,0,0))
def vol(s):return sum(abs(t.Volume())for t in s.Solids())
def iv(s,t):return vol(s.intersect(t))
def roll(q,phi):return q.rotate((138,-4,z),(140,-4,z),phi)
def loc(q,dy=0,dz=0):return q.translate((0,dy,dz))
key='Q2_1_'
plate=g[key+'strip']
shell=g['Q2_shell']
lock=g[key+'lock']
tab=g[key+'tab']
def pilot(y):
 return cx(140.5,143.2,y,1.5).fuse(cq.Solid.makeCone(1,1.5,.50,(140,y,z),(1,0,0)))
def pad(y,Y):return bx(143,146.8,y,Y,-5,5)
dim=1.62
single=pilot(11)
slotted=pilot(-11)
def guide(L=1):
 a,b=-11-L/2,-11+L/2
 return cx(137,144,a,dim).fuse(cx(137,144,b,dim),bx(137,144,a,b,-dim,dim)).clean()
# One monolithic leaf and one longer tapped strip. Original screw centres and grip remain.
skin=shell.fuse(pad(7.95,15),pad(-15,-7.95),single,slotted).clean()
stop=plate.fuse(bx(138,143,7.95,15,-4.5,4.5),bx(138,143,-15,-7.95,-4.5,4.5)).clean()
strip=stop.cut(cx(137,144,11,dim),guide()).clean()
for t in (skin,strip):assert t.isValid()and len(t.Solids())==1
print('seat',iv(skin,strip),iv(skin,lock),iv(skin,tab))
def land(phi):
 # A Boolean involving coplanar surfaces can miss a land. Independent cylindrical-only lower bound.
 r=1.5;R=dim;d=30*math.sin(math.radians(abs(phi)/2))
 if d<=R-r:return 0
 A=r*r*math.acos((d*d+r*r-R*R)/(2*d*r))
 A+=R*R*math.acos((d*d+R*R-r*r)/(2*d*R))
 A-=.5*math.sqrt((-d+r+R)*(d+r-R)*(d-r+R)*(d+r+R))
 return 2.5*(math.pi*r*r-A)
rows=[]
for phi in (-2.2,-1,-.5,-.45,-.4,0,.4,.45,.5,1,2.2):
 old=roll(plate,phi);q=roll(strip,phi)
 d=16*math.sin(math.radians(abs(phi)/2))
 rows.append(dict(deg=phi,m4_center_shift_mm=d,linear_margin_mm=.30-d,old_wall_mm3=iv(old,shell),
                  wall_raw_mm3=iv(q,skin),round_raw_mm3=iv(q,single),slot_raw_mm3=iv(q,slotted),
                  land_lower_mm3=land(phi),land_only_confirm_mm3=iv(q,cx(140.51,142.99,11,1.5)),
                  blocked=int(land(phi)>1e-6)))
save('roll',rows)
rows=[]
for state,nominal,delta in [('center',0,0),('register -.1',-.1,0),('register +.1',.1,0),('register +.13',.13,0),('vertical +.13',0,.13)]:
 for d in [25,8,3.5,3,2.6,2.5,1,.05,0]:
  q=strip.translate((-d,nominal,delta))
  rows.append(dict(placement=state,remaining_mm=d,shell_overlap_mm3=iv(q,skin)))
save('load',rows)
rows=[]
for slip in [0,.1,.12,.13,.25,.5,.62,.63,.75]:
 for case,slot in [('fixed_pitch',0),('relief',1)]:
  pin=loc(slotted,slip)
  t=stop.cut(cx(137,144,11,dim),guide(slot)if slot else cx(137,144,-11,dim))
  rows.append(dict(type=case,pitch_error_mm=slip,intrusion_mm3=iv(t,pin)))
save('pitch',rows)
table=[];weights=[]
for n,a,b,rho in [('shell',shell,skin,1.27),('strip',plate,strip,7.85)]:
 weights.append(dict(name=n,old_mm3=vol(a),new_mm3=vol(b),density_g_cm3=rho,delta_g=(vol(b)-vol(a))*.001*rho))
save('mass',weights)
# Conservative transverse fit of the two post centres, no friction credit.
for c in [0,.05,.1,.12,.15,.17,.2,.21,.24,.3]:
 ang=math.asin(2*c/22)
 for label,lever in [('M3',15),('M4',7)]:
  ry=c+lever*(1-math.cos(ang))
  bound=math.hypot(ry,c)
  table.append(dict(feature=label,radial_mm=c,maximum_deg=math.degrees(ang),bore_bound_mm=bound,
                    remaining_location_mm=.3-bound))
save('budget',table)
staged={k:v for k,v in g.items()if k not in [key+'strip','Q2_shell',key+'tab']}|{'Q2_shell_K':skin,'Q2_1_strip_K':strip}
assert len(staged)==6
save('order',[dict(part=k,mm3=vol(q))for k,q in staged.items()])
w=cq.Compound.makeCompound([rz(q,254)for q in staged.values()])
w.exportStep(str(out/'Q2-key.step'));w.exportBrep(str(out/'Q2-key.brep'))
t=cq.importers.importStep(str(out/'Q2-key.step')).val().Solids()
assert len(t)==6 and all(s.isValid() for s in t)
print('step max abs mm3',max(abs(vol(x)-vol(y))for x,y in zip(staged.values(),t)))

# Additional material lies within the leaf height. Screen neighboring vehicle solids, including the aft shoulder web.
import zipfile
raw=Path(sys.argv[3]).read_bytes()
with zipfile.ZipFile(io.BytesIO(raw)) as pack:
 assert hashlib.sha256(pack.read('order.txt')).hexdigest()=='f1e1f2ddedcbab6409fe39cc0c1951631d58dcb13c74c5d3ce34efbd186b9b35'
 assert hashlib.sha256(pack.read('assembly.brep')).hexdigest()=='c1874d72a96fe686d42f21fea813e0e14c4d613546f54c13142d9228f1c4c2bb'
 body=dict(zip(pack.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(pack.read('assembly.brep'))).Solids(),strict=True))
assert len(body)==2035
def ext(q):
 b=q.BoundingBox()
 return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def overlap(a,b):return all(min(a[i+3],b[i+3])-max(a[i],b[i])>1e-6 for i in range(3))
r=[];static={}
for k,t in body.items():
 if k in ('Q2_shell','Q2_1_strip'):continue
 B=ext(t)
 if B[2]<976 and B[5]>918:static[k]=(B,t)
for disp in (0,.5,2,5,10,25,50,85,150,250,390):
 for key,part in [('strip',strip),('skin',skin)]:
  q=rz(part,254).translate((-disp,0,0));Q=ext(q)
  hits=[];n=0
  for k,(B,t)in static.items():
   if disp and (k.startswith('Q2_')or k in ('J24_M4_2_2','J24_M4_2_3')):continue
   if overlap(Q,B):
    n+=1
    v=iv(q,t)
    if v>1e-5:hits.append('%s %.6f'%(k,v))
  r.append(dict(negative_x_mm=disp,item=key,near=n,hits=len(hits),mm3=' | '.join(hits)))
save('vehicle',r)
