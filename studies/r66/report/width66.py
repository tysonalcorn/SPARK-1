# SPDX-License-Identifier: MIT
"""Independent G64 width check. Pass staged results directory or, with --cad, G64 archive for original native verification."""
import csv,io,sys,zipfile,hashlib,math
from pathlib import Path
if '--cad' in sys.argv:
 z=zipfile.ZipFile(sys.argv[1])
 digest=hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()
 assert digest=='80e10285b57a59db56da8afab11ce04f25ee35b75f5b2797bb910eb104f14554' and len(z.namelist())==109 and not z.testzip()
 print('G64',digest)
 def data(n):return z.read('studies/g64/results/'+n)
else:
 def data(n):return (Path(sys.argv[1])/n).read_bytes()
def tab(n):return list(csv.DictReader(io.StringIO(data(n+'.csv').decode())))
p=tab('projection');m=tab('mass64');t=tab('triangle')
def one(a,**keys):
 r,=[r for r in a if all(r[k]==str(v) for k,v in keys.items())]
 return r
def check(x,y):assert abs(float(x)-float(y))<1e-4,(x,y)
layouts={'original':0.,'26in':30.7,'27in':56.1,'28in':72.6}
D={}
for tag,offset in layouts.items():
 b=217.5+offset
 for a in m:
  if a['mode']!='travel' or a['estimate']=='base':continue
  for bias in (0,24):
   # Signed distance of center from LF-RR edge when RF unsupported.
   u=176-float(a['x'])-bias
   v=b-float(a['y'])+bias
   margin=(v*374-u*2*b)/math.hypot(374,2*b)
   r=one(t,layout=tag,pose=a['pose'],estimate=a['estimate'],bias=bias)
   check(r['front_R'],margin)
   D[tag,a['pose'],a['estimate'],bias]=margin
 f=[one(p,layout=tag,angle=d) for d in [-5,5]]
 left=max(float(q['left'])for q in f); right=max(float(q['right'])for q in f)
 free=(812.8-2*25-max(float(q['width'])for q in f))/2
 fixed=(812.8-2*25-left-right)/2
 print(tag,'half-track',b,'folded growth unbiased / max folded / max all mm',*(round(v,4)for v in [D[tag,'park','limit',0],max(v for (k,s,_,_),v in D.items() if k==tag and s=='park'),max(v for (k,*_),v in D.items() if k==tag)]))
 print('opening per side mm at 0 deg, +/-5 deg recentered, +/-5 deg fixed robust center, fixed original offset',*(round(v,4)for v in [(812.8-float(one(p,layout=tag,angle=0)['width']))/2-25,free,fixed,812.8/2-25-max(left+31.85,right-31.85)]))
print('48 signed distances match, positive denotes outside')
if '--cad'in sys.argv:
 import cadquery as cq
 with zipfile.ZipFile(io.BytesIO(data('G64.zip')))as g:
  solids=dict(zip(g.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(g.read('assembly.brep'))).Solids(),strict=True))
 bounds={r['id']:tuple(map(float,r['bounds'].split()))for r in tab('G64')}
 assert len(solids)==2568 and set(solids)==set(bounds)
 for n,body in solids.items():
  b=body.BoundingBox()
  for a,c in zip(bounds[n],(b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)):check(a,c)
 for tag,offset in layouts.items():
  for angle in (-5,0,5):
   f=one(p,layout=tag,angle=angle)
   for sign,side in ((1,'left'),(-1,'right')):
    candidates=[]
    for n,(x,y,_,X,Y,_) in bounds.items():
     d=math.copysign(offset,y+Y)if n.startswith(('P9_','W9_','LF_','LB_','RF_','RB_'))else 0
     bound=max(sign*(i*math.sin(math.radians(angle))+(j+d)*math.cos(math.radians(angle)))for i in(x,X) for j in(y,Y))
     if bound>=float(f[side])-.01:candidates.append((n,d))
    def support(v):
     n,d=v
     b=solids[n].translate((0,d,0)).rotate((0,0,0),(0,0,1),angle).BoundingBox()
     return max(sign*b.ymin,sign*b.ymax)
    value=max(support(v)for v in candidates)
    check(value,f[side])
 print('2568 BREP bodies reconciled and 24 transverse extrema matched after 0/26/27/28 width comparisons at -5,0,+5 degrees')
 sys.exit(0)


# Contact disappearance. Exact lower bound comes from front axle equilibrium and
# maximizing rear-right load, leaving at least 5 N at the left rear.
out={};sides=[];actual=[];free=[];grips=[]
for r in tab('reserve'):
 if r['mode']!='separate_brake':continue
 a=one(m,pose='park',estimate=r['stack'],mode='travel')
 k,x,y,h=(float(a[v])for v in ('kg','x','y','z'))
 w=k*9.80665/math.hypot(1,.02)
 d=.02+float(r['a'])*math.hypot(1,.02)
 X=x+float(r['bias'])+h*d*float(r['sign']);Y=y-float(r['bias'])
 F=w*(X+198)/374;side=-float(r['contact_y'])
 min_rf=max(5,((217.5-Y)*w-435*(w-F-5))/(side+217.5))
 check(min_rf,r['min_static_N'])
 out[side]=max(out.get(side,0),min_rf)
 if side==217.5 and r['a']=='0.05':
  right=w*(217.5-Y)/435
  sides.append(1.5*.075*right*d)
  # For a chosen front-right normal, the other three normal forces are fixed.
  # Each side's brake demand is achievable iff its two nonnegative capacities suffice.
  def feasible(rf_braked):
   lo=max(5,F+right-w+5);hi=min(F-5,right-5)
   cap=5/(1.5*.075)
   candidates=[lo,hi,cap*1.5/.2,F-cap*1.5/.6,right-cap*1.5/.2,F+right-w+cap*1.5/.6]
   def t(N,mu):return min(cap,N*mu/1.5)
   for n in candidates:
    if not lo-.0001<=n<=hi+.0001:continue
    if t(F-n,.6)+t(w-right-F+n,.6)>=(w-right)*d-1e-7 and (t(n,.2) if rf_braked else 0)+t(right-n,.2)>=right*d-1e-7:return True
   return False
  actual.append(feasible(True));free.append(feasible(False))
assert len(actual)==sum(actual)==12 and not any(free)
print('minimum vertical force peaks N vs inward/actual/wide reaction',*(round(out[k],2)for k in sorted(out)))
print('RF braked / free feasible of 12',sum(actual),sum(free),'rear-only required max Nm',round(max(sides),3))
tol=tab('tolerance')
assert sum(int(float(t['overlap'])>0 and float(t['min_bore'])>0 and float(t['side'])>0)for t in tol)==99
print('positive tolerance stack',99,'of',len(tol))
pairs=tab('paired')
assert all(int(i['both'])==int(i['first'])*int(i['last'])for i in pairs)
lost=[i for i in pairs if int(i['lost'])]
assert not any(int(i['both'])for i in lost)
print('paired torque-loss excluded across layouts',len(lost))
from decimal import Decimal as D
items=tab('corner_cost')
for cur in ('USD','JPY'):
 r=one(tab('price'),cur=cur,mode='all_partial')
 for col in ('first_low','first_high','four_low','four_high'):
  check(float(sum(D(i[col])for i in items if i['ccy']==cur and i[col]!='TBD')),r[col])
 print('G64 first and group of four partial',cur,*(r[k]for k in ('first_low','first_high','four_low','four_high')))

w=one(tab('width_cost'),layout='28in')
check(float(w['tube_kg'])+float(w['M8body_kg']),.65998649)
base=float(one(m,pose='park',estimate='base',mode='travel')['kg'])
bus=float(one(m,pose='park',estimate='bus',mode='travel')['kg'])
trial=one(tab('mission'),pose='park',L43=0,assumedY=0,assumedZ=310)
check(bus+.33+.01596163+4.5,trial['kg'])
print('G64 mass kg folded / extra bus / overlay',base,round(bus-base,6),trial['kg'])

