"""Independent R51 scene reconstruction and service checks."""
from pathlib import Path
import csv,io,math,itertools,cadquery as c
c.Shape._bool_op.__defaults__=(False,)
g=Path('../G47/studies/g47/results')
e=Path('../EE48/hardware/electrical/ee48')
def rows(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
from functools import cache
@cache
def bb(s):
 b=s.BoundingBox()
 return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def occ(n):
 ss=c.Shape.importBrep(io.BytesIO((g/(n+'.brep')).read_bytes())).Solids()
 rr=rows(g/(n+'.csv'))
 assert len(rr)==len(ss)==len({q['id'] for q in rr})
 assert max(abs(a-b) for r,s in zip(rr,ss) for a,b in zip(map(float,r['bounds'].split()),bb(s)))<.001
 return {r['id']:s for r,s in zip(rr,ss)}
def step(n):return c.importers.importStep(str(e/('EE48-'+n+'.step'))).val().Solids()
def xyz(rr):
 m=sum(float(t['kg']) for t in rr)
 return [m]+[sum(float(t['kg'])*float(t[z]) for t in rr)/m for z in 'xyz']
def tab(n):return rows(e/('tables/'+n+'.csv'))
def vol(a,b):return sum(abs(s.Volume()) for s in a.intersect(b).Solids())
def check(A,B):
 bounds={n:bb(q) for n,q in B.items()};hits=[]
 for n,q in A.items():
  b=bb(q)
  for k,t in bounds.items():
   if all(b[i+3]>t[i]+1e-6 and b[i]<t[i+3]-1e-6 for i in range(3)):
    v=vol(q,B[k])
    if v>1e-4:hits.append((n,k,round(v,4)))
 return hits
def same(s,t):
 assert max(abs(a-b)for a,b in zip(bb(s),bb(t)))<.001 and abs(s.Volume()-t.Volume())<.01
a=occ('vehicle');l=occ('loaded_D')
rr=tab('payload');st=step('cassette');ex=step('exit');off=step('transfer')
print('Original mounted, loaded fixture scene, STEP views',len(a),len(l),len(st),len(ex),len(off))
assert len(st)==len(rr)==len(ex)-3
d={r['id']:t for r,t in zip(rr,st)}
for t,q,r in zip(st,ex,rr):
 same(t,q)
 if r['basis']!='allowance':
  density=7.85 if r['basis']=='steel' else 2.70
  assert abs(t.Volume()*density*1e-6-float(r['kg']))<1e-6
 assert max(abs(z-float(r[k])) for k,z in zip('xyz',t.Center().toTuple()))<1e-4
moving={r['id']:r for r in rows(g/'cart_mass.csv') if r['id'].startswith('D')}
assert len(moving)==32 and moving.keys()<=a.keys()
led=rows(g/'ledger.csv')
print('Base sum, removed, substituted, final',xyz(led),xyz(list(moving.values())),xyz(rr),xyz(led+tab('delta_mass')))
assert abs(xyz(led+tab('delta_mass'))[0]-107.4671584)<.00001
retained={n:q for n,q in a.items() if n not in moving}
lead,deck,skin=ex[-3:]
for n,q in [('D0deck',deck),('Dfore_cover',skin)]:
 print(n,'removed material mm3',round(retained[n].Volume()-q.Volume(),3))
 retained[n]=q
print('EE48 substituted scene incl stub, no L25 skin replacement',len(retained)+len(d)+1)
B={k:bb(v) for k,v in (retained|d|{'stub':lead}).items()}
for i in range(3):
 low=min((r[i],n)for n,r in B.items());hi=max((r[i+3],n)for n,r in B.items())
 print('xyz'[i],low,hi,round(hi[0]-low[0],4))
for deg in [0,5,-5,6,-6,10,-10]:
 ss=math.sin(math.radians(deg));cc=math.cos(math.radians(deg))
 ext=[(x*ss+y*cc,k) for k,r in B.items() for x,y in itertools.product(r[0::3],r[1::3])]
 i,j=min(ext),max(ext)
 print(deg,'occurrence-box projection',i,j,'centered margin beyond 25',round((812.8-j[0]+i[0])/2-25,3),'fixed-origin',round(381.4-max(-i[0],j[0]),3))
print('park',check(d,retained),'stub',check({'stub':lead},retained|d))
strip=('D0lock','Dgate','Dlid_','Dbeam_screw','Daft_cover','Dfore_cover','Dface_bar')
live={n:q for n,q in retained.items() if not n.startswith(strip)}
fw=dict(list(l.items())[:31])
slide={k:s.translate((0,5,0))for k,s in fw.items() if k in ('screw','index','lockcheck','crosshead','coupling-121','coupling89')}
fixed={k:s for k,s in fw.items() if k not in slide}
for q,t in zip(off,({n:s.translate((0,240,0)) for n,s in (slide|d).items()}|fixed).values(),strict=True):same(q,t)
print('moving end verified',len(off),'fixture moving',len(slide),'stationary',len(fixed))
n=0
for x in [0,1,3,10,30,45,60,80,100,130,150,165,180,200,225,239,240]:
 m={k:q.translate((0,x,0))for k,q in (slide|d).items()}
 hits=check(m,live|fixed)
 if hits:print('nominal',x,hits)
 else:n+=1
print(n,'nominal clear states')

for deg in [-.35,.35]:
 for x in [0,160,240]:
  w={k:q.rotate((0,253,214),(1,253,214),deg).translate((0,x,.25))for k,q in d.items()}
  print('offset',deg,x,check(w,live|fixed))
A=d['floor']
for ang,stop in [(.35,'D0bed'),(-.35,'D0back1'),(-.35,'Dwing47_bed312')]:
 lo,hi=0.,abs(ang)
 for _ in range(15):
  mid=(hi+lo)/2
  v=vol(A.rotate((0,253,214),(1,253,214),math.copysign(mid,ang)).translate((0,0,.25)),retained[stop])
  if v>.0001:hi=mid
  else:lo=mid
 print('first floor hit bracket deg',stop,math.copysign(lo,ang),math.copysign(hi,ang))
for j in [-4,-3.1,-3,-2,0,2,3,3.1,4]:
 print('lead x sensitivity',j,check({'lead':lead.translate((j,0,0))},{'deck':deck,'cover':skin}))
print('unsupported overhang onset y motion mm',339-xyz(rr)[2])
