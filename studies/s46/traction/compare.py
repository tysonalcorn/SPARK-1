# SPDX-License-Identifier: MIT
"""Mutually exclusive second H20 drive-source placements. No load or operational release."""
from read import *
def csvr(n):return list(csv.DictReader(open(n+'.csv')))
def box(a):return cq.Solid.makeBox(*(a[i+3]-a[i] for i in range(3)),a[:3])
def tube(a,axis):
 z=list(a)
 for j in range(3):
  t=-1 if axis==j else 2
  z[j]+=t;z[j+3]-=t
 return box(a).cut(box(z)).Solids()[0]
def common(a,b):return sum(abs(v.Volume()) for v in a.intersect(b).Solids())
def envelope(boxes):
 bs=list(boxes)
 return tuple(f(v[i] for v in bs) for i,f in enumerate([min]*3+[max]*3))
def norm(a):return [float(q)for q in a.split()]
def shift(a,d):return tuple(v+d[i%3] for i,v in enumerate(a))
def expand(a,h):return tuple(v+(-h if i<3 else h)for i,v in enumerate(a))
def loadmass(P):
 t=sum(w for w,c in P)
 return (t,*[sum(w*c[j] for w,c in P)/t for j in range(3)])
src=sys.argv[1];D=load(src);base={k:bb(v)for k,v in D.items()}
print('CAD',len(D),flush=True)
C={r['id']:r for r in csvr('cart')if r['group'] in ['cap','cart']}
assert len(C)==31 and all(k in D for k in C)
for k,r in C.items():assert math.dist(base[k],norm(r['bounds']))<.001
pairs=[];parts=[];stat=[];tests=[];routes=[]
def screen(tag,k,s,Q):
 a=bb(s);n=0
 for j,t in Q.items():
  if near(a,base[j] if j in base else bb(t)):
   v=common(s,t)
   pairs.append([tag,k,j,round(v,6)])
   if v>.0001:n+=1;print('CLASH',pairs[-1],flush=True)
 return n
def challenge(tag,h,k,a,ob):
 hits=[j for j,b in ob.items() if near(expand(a,h),b,-.00001)]
 tests.append([tag,k,h,text(a),len(hits),' '.join(hits)])
 return len(hits)
def setup(tag):
 A=tag=='aft';R=tag=='edge'
 W={};masses={}
 def put(k,v,d=2.7,m=None):
  assert v.isValid()and len(v.Solids())==1,k
  W[k]=v.Solids()[0];masses[k]=m if m is not None else W[k].Volume()*d*1e-6
 def transform(s):
  if A:return s.rotate((0,0,0),(0,0,1),90).translate((-346,-51,-55))
  if R:return s.rotate((0,0,0),(1,0,0),90).translate((-124,516,461))
  return s.translate((-124,272,121))
 for k,r in C.items():
  put('cart_'+k,transform(D[k]),m=float(r['g'])/1000)
 x,y,z,X,Y,Z=envelope(map(bb,W.values()));print(tag,text((x,y,z,X,Y,Z)),flush=True)
 if R:z-=4
 if A:
  # End faces retain clearance for the sealed cap. The connector withdrawal lane is a separate veto gauge.
  for i,j in enumerate([-118,118]):
   put('fixed_runner'+str(i),tube((-443,j-8,169,-174,j+8,191),0))
  a,b,c,d=-442,-161,-249,201
 else:
  # Two over-pod support frames, conditional rail receiver. Preserve the outer panel and report penetration.
  for i,j in enumerate([-201,221]):
   put('fixed_riser'+str(i),tube((j-8,111,169,j+8,127,345),2))
   put('fixed_runner'+str(i),tube((j-8,111,345,j+8,Y+8,367),1))
  a,b,c,d=-236,y-8,231,Y+8
 put('floor',box((a,b,z-3,c,d,z)))
 # Shell as open-topped extruded alloy pan with independent lid proxy. Encloses the cart, no structural credit.
 q=box((x-6,y-6,z,X+6,Y+6,Z+4)).cut(box((x-4,y-4,z-1,X+4,Y+4,Z+5)))
 # Two capped access apertures retain an extra 4 mm on each side of the inherited gauge.
 for i in [-1,1]:
  y0=42*i
  q=q.cut(transform(box((245,y0-18,275,252,y0+18,303))))
  put('port_window'+str(i),transform(box((249,y0-21,272,252,y0+21,306))),1.2)
 put('perimeter',q)
 put('roof',box((x-6,y-6,Z+4,X+6,Y+6,Z+6)))
 # End blocks act against cart nose, never against terminal guards.
 for s in [-1,1]:
  put('rear_pad'+str(s),transform(box((-105,s*65-9,251,-101,s*65+9,328))),.25)
  put('front_pad'+str(s),transform(box((198,s*72-7,254,247,s*72+7,327))),.25)
 for s in [-1,1]:
  yy=-91 if s==-1 else 87
  put('side_pad'+str(s),transform(box((-95,yy,255,190,yy+4,327))),.25)
 put('top_pad',transform(box((-94,-80,333,190,80,337))),.25)
 # Original forward transfer eye must remain in the case.
 return W,masses
def budget(tag,W,masses):
 P=[(masses[k],v.Center().toTuple())for k,v in W.items()]
 p,*c=loadmass(P)
 for k,v in W.items():parts.append([tag,k,round(masses[k],7),text(v.Center().toTuple()),text(bb(v))])
 for case in ['reference','as_adjusted']:
  for r in csvr('reference'):
   if r['case']!=case or float(r['object_kg'])!=.5:continue
   m=float(r['kg']);c0=[float(r[k])for k in 'xyz']
   for extra in [0,4]:
    mass,x,y,z=loadmass([(m,c0),(-p,(0,0,205)),(extra,c)]+P)
    u=(x+13)/189;v=y/236
    frac=(1+abs(u))*(1+abs(v))*1.5/4
    miss=(abs(u)+abs(v))/math.hypot(1/189,1/236)
    drag=.055*.0675*1.5*mass*9.80665
    tau=1.5*mass*9.80665*frac*math.sqrt(2*.0675*.00635-.00635**2)
    stat.append([tag,case,extra,p,*c,20-p,mass,x,y,z,(1+u)/2,(1-v)/2,miss,tau+drag/4,tau+drag,23.6-tau-drag])
for tag in ['aft','flat','edge']:
 W,M=setup(tag);Q=D.copy();B=base.copy()
 if tag!='aft':
  orig=Q['S9_cap1'];q=orig.cut(box((210,108,170,232,130,202))).clean()
  assert q.isValid() and len(q.Solids())==1
  print('cap reduction',orig.Volume()-q.Volume(),flush=True)
  screen(tag+'_original','fixed_riser1',W['fixed_riser1'],{'S9_cap1':orig})
  Q['S9_cap1']=q
  save('side-only-replaces.zip',{'S9_cap1':q.Solids()[0]})
 save(tag+'.zip',W)
 for k,s in W.items():screen(tag,k,s,Q);Q[k]=s
 for k,s in W.items():
  if k.startswith('fixed'):continue
  a=bb(s);d=(-450,0,0)if tag=='aft'else(0,420,0)
  sweep=envelope([a,shift(a,d)])
  for h in [0,2,5]:challenge(tag,h,'withdraw_'+k,sweep,B)
 allW={k:bb(v)for k,v in W.items()}
 for r in csvr('tools'):challenge(tag,0,'tool_'+r['id'],norm(r['bounds']),allW)
 for k in C:
  a=base[k]
  challenge(tag,2,'payload_'+k,envelope([a,shift(a,(500,0,0))]),allW)
 for k in ['HC','HCplate','B5','B5plate']:
  if k not in base:continue
  a=base[k];challenge(tag,2,'electronics_'+k,envelope([a,shift(a,(-500,0,0))]),allW)
 for s in [-1,1]:
  k='cart_cap'+str(s);a=allW[k];d=(0,85,0)if tag=='aft'else(85,0,0)
  challenge(tag,2,'mate_'+k,envelope([a,shift(a,d)]),base)
  tool=box(expand(envelope([a,shift(a,d)]),2));screen(tag,'mate_lane'+str(s),tool,{j:t for j,t in W.items()if not j.startswith(('cart_','port_window'))}|D)
  if tag=='aft':
   for j in ['floor','perimeter','side_pad-1']:
    a1=expand(bb(W[j]),5)
    u=box(envelope([a1,shift(a1,(-450,0,0))]))
    screen(tag,'expanded_'+j,u,{('L' if s==1 else 'R')+'_rail':D[('L' if s==1 else 'R')+'_rail']})
 budget(tag,W,M)
 x,y,z,X,Y,Z=envelope(list(B.values())+list(allW.values()))
 for ang in [0,2,5,10]:
  r=math.radians(ang);span=(Y-y)*math.cos(r)+(X-x)*math.sin(r)
  routes.append([tag,ang,X-x,Y-y,Z,span,(812.8-span)/2,math.hypot(max(X,-x),max(Y,-y))])
 print('done',tag,flush=True)
 check=load(tag+'.zip')
 assert set(check)==set(W)and all(t.isValid() and math.dist(bb(t),bb(W[k]))<1e-4 and abs(t.Volume()-W[k].Volume())<.001 for k,t in check.items())
write('interference','variant part neighbor common_mm3',pairs)
write('parts','variant id kg center bounds',parts)
write('sweep','variant test growth_mm bounds hits IDs',tests)
write('stability','variant model added_growth_kg allocated_kg inX inY inZ remaining20kg gross_kg x y z front_fraction right_fraction lost_mm Nm_shared Nm_one margin23p6',stat)
write('passage','variant yaw_deg length width height span margin_each_at812p8 turn_radius_bound',routes)
