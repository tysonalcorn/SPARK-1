"""Two-regulator balance witness. This is a different signed delta from L30's 36 V card."""
import csv,math,pathlib,collections
from decimal import Decimal as D
from math import sin,cos,atan2,acos,hypot,radians,degrees
p=pathlib.Path('../EE53/hardware/electrical/ee53/tables')
def read(k,p=p):
 with (p/(k+'.csv')).open()as t:return list(csv.DictReader(t))
def aggregate(t):
 return [sum(float(s['kg'])*(float(s[h])if h else 1) for s in t)for h in ('','x','y','z')]
g=pathlib.Path('../G52/studies/g52/results')
W={(t['case'],t['unit']):t for t in read('weights',g)if (t['kit'],t['head'],t['electric'])==('two','S50A-L29','shared')}
S=read('signed');M=read('mass')
for group in sorted(set(t['group']for t in S)):
 a=[x for x in S if x['group']==group]
 print(group,len(a),round(aggregate(a)[0],6))
for t in M:
 ref=W[t['case'],t['unit']]
 diff=[0,0,0,0] if t['study']=='reference'else[0,-174,2814,1482]
 a=[x+y for x,y in zip(aggregate([ref]+S),diff)]
 b=aggregate([t])
 assert abs(float(t['parent_kg'])-float(ref['kg']))<1e-6
 assert abs(a[0]-b[0])<1e-6 and max(abs(x-y)for x,y in zip(a,b))<.0005
print('mass rows',len(M),'signed delta kg',round(aggregate(S)[0],7))
for src,file in [(p,'delta'),(pathlib.Path('../L30'),'BOM30')]:
 paid=[x for x in read(file,src) if x.get('section','study')=='study' and x.get('extended_USD',x.get('USD_extended'))!='TBD']
 sub=D()
 for x in paid:
  amount=D(x.get('extended_USD',x.get('USD_extended')))
  assert D(x['quantity'])*D(x.get('unit_USD',x.get('USD_each')))==amount
  sub+=amount
 print('priced partial (separate configurations)',file,len(paid),sub)
for t in M:
 if t['case']!='reach500' or t['unit']!='5.0':continue
 m,x,y,z=[float(t[a])for a in ('kg','x','y','z')]
 print(t['study'],m,x,y,z)
 for s in [-1,1]:
  a=atan2(197*s+5,-384)-s*acos(29.36875/hypot(384,197*s+5))
  free=(182-x-24-.02*z)*cos(a)+(-5-y-24*s)*sin(a)
  force=22.2*1219/(m*9.80665)
  def remaining(phi):return free-force*cos(phi-a)
  MM=[remaining(theta)for theta in [0,s*radians(30),a]]
  print('loss',('FR' if s<0 else 'FL'),'axial/30deg/normal mm',*[round(c,4)for c in MM], 'extra rear mm of 6 kg for normal at fixed YZ', round(-MM[2]*m/6/cos(a),3))
  assert next(abs(float(h['planar'])-MM[0])<.001 for h in read('redistribution')if h['study']==('as routed' if t['study']=='reference'else 'on deck') and h['missing']==('FR'if s<0 else 'FL'))
  if t['study']=='on_deck':assert MM[2]<0
for temp in [20,80]:
 # Pure copper AWG28 sensitivity, 0.0804 mm2. This is not a supplier wire or contact rating.
 r=1.2*.01724/.0804*(1+.00393*(temp-20));i=2*(45/.8)/(18+math.sqrt(18**2-4*r*(45/.8)))
 print('at copper temp C, roundtrip ohm, current A, load V, lead heat W',temp,*[round(c,5)for c in (r,i,18-i*r,i*i*r)])

# Absolute single U-pack translation upper bound for this same challenge.
scene=read('scene'); rear=min(float(t['bounds'].split()[0]) for t in scene);ground=min(float(t['bounds'].split()[2])for t in scene)
ref=next(t for t in M if t['study']=='reference'and t['unit']=='5.0'and t['case']=='reach500')
m,x,y,z=[float(ref[k])for k in ('kg','x','y','z')]
ub=next([float(n)for n in s['bounds'].split()]for s in scene if s['id']=='U_foam')
x0,y0,z0=[(ub[k]+ub[k+3])/2 for k in range(3)]
assert (x0,y0,z0)==(-16,-250,260.5)
for X,Z in [(-45,507.5),(rear+312/2,ground+153/2),(rear,ground)]:
 for half in (30,90):
  lines=[]
  for s in (-1,1):
   a=atan2(197*s+5,-384)-s*acos(29.36875/hypot(384,197*s+5))
   nx,ny=cos(a),sin(a)
   assert nx>0
   F=22.2*1219/(m*9.80665)*cos(max(0,abs(a)-radians(half)))
   slack=(182-x-6*(X-x0)/m-24-.02*(z+6*(Z-z0)/m))*nx+(-5-y-s*24)*ny-F
   lines.append((slack,-6*ny/m))
  (u,a),(v,b)=lines
  assert a>0>b
  p=(v-u)/(a-b)
  print('optimistic XZ, load cone, ideal U pack Y, worst common planar mm',X,Z,half,round(y0+p,3),round(u+a*p,4))
  if half==90:assert u+a*p<0

