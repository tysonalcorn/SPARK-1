# SPDX-License-Identifier: MIT
"""S62 offline physics replay. Four unilateral ground contacts, static longitudinal-only model."""
from pathlib import Path
import csv,sys,math,itertools,collections
S=Path(sys.argv[1])
def read(name):
 with (S/(name+'.csv')).open()as f:return list(csv.DictReader(f))
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
def place(Q,lost,u,v,h,gap=6.):
 count=0
 # Three points define the post-loss supporting plane. Barycentric weights
 # give the reaction vector and the shift of the gravity projection.
 for skip in range(3,-1,-1):
  i,j,k=[b for b in range(4)if b!=skip]
  def bary(q):
   D=cross(Q[i],Q[j],Q[k]);a=[0.]*4
   a[i]=cross(Q[j],Q[k],q)/D;a[j]=cross(Q[k],Q[i],q)/D;a[k]=1-a[i]-a[j]
   return a
  def delta(q):return -gap*bary(q)[lost]
  if delta(Q[skip])<(-gap if skip==lost else 0.)-1e-7:continue
  ux=u-h*(delta((1.,0.))-delta((0.,0.)))
  vy=v-h*(delta((0.,1.))-delta((0.,0.)))
  n=bary((ux,vy))
  if min(n)>=-1e-8:count+=1;yield vy,n
 if not count:raise ValueError('No supporting contact set')
def force_threshold(request,stations):
 # Smallest t with sum of c_i * min(t, h_i) >= request
 if request<=1e-7:return 0.
 slope=sum(c for h,c in stations)
 for h,c in sorted(stations):
  if slope*h>=request-1e-7 and slope>1e-9:return request/slope
  request-=c*h;slope-=c
 return math.inf
def need(Y,M,L,W,y):
 # Each variable contact traces a segment (force, moment). Project
 # onto normals of all segment directions to test rectangle-sum membership.
 threshold=0.
 for center,orient in itertools.product([None]+list(Y),(-1,1)):
  a=[orient*(v-center)if center is not None else orient for v in Y]
  required=orient*W*(y-center if center is not None else 1.)-sum(q*c for q,c in zip(a,L))
  threshold=max(threshold,force_threshold(required,[(max(0,j-l),q)for j,l,q in zip(M,L,a)if q>0]))
 return threshold
def cases():
 for r in read('mass'):
  if r['pose']not in ('park','sizing'):continue
  tag,pose=r['plan'],r['pose'];m,x,y,z=(float(r[k])for k in ('kg','x','y','z'))
  B=245.5 if tag[0]=='U' else 217.5
  A=[(X,Y)for X in (176,-198)for Y in (B,-B)]
  W=m*9.80665
  for sign,dx,dy,d,j in itertools.product((-1,1),(-24,0,24),(-24,0,24),(.0,.05),range(4)):
   u=x+dx+sign*(d+.02)*z;v=y+dy
   n=[(u+198 if i<2 else 176-u)/374*(1+v/a[1])/2 for i,a in enumerate(A)]
   Q=A[:];Q[j]=(A[j][0],math.copysign(182.,A[j][1]))if tag[1]=='K'else(75 if j<2 else -96,math.copysign(204.8,A[j][1]))
   branches=list(place(Q,j,u,v,z))
   for mu,mode in itertools.product((.2,.6),('zero','lost','secondary','drag','jam')):
    vals=[]
    for w,a in branches:
     all_tires=mode in ('zero','jam')
     coord=[b[1]for b in (A if all_tires else Q)]
     loads=[W*b for b in (n if all_tires else a)]
     cs=[mu if b<0 else .6 for b in coord]
     cap=[p*c/1.5 for p,c in zip(loads,cs)]
     fixed=[0.]*4
     if mode in ('zero','lost'):cap[j]=0.
     if mode in ('drag','jam'):cap[j]=fixed[j]=loads[j]*(.2 if mode=='drag' else cs[j])
     val=need(coord,cap,fixed,W*(d+.02),v if all_tires else w)*.1125
     vals.append(val)
    yield (tag,pose,d,mode,mu),vals,(tag,pose,sign,dx,dy,d,j)
obs=collections.defaultdict(list)
seen=collections.Counter()
flips=collections.Counter()
witness={}
for k,vals,row in cases():
 obs[k].append((vals[0],row[-1]))
 if len(vals)>1 and k[-2] not in ('zero','jam'):
  seen[row]=len(vals)
  for T in (5,7,11.5):
   if min(vals)<=T<max(vals):
    flips[T,'first_pass'if vals[0]<=T else 'first_fail']+=1
    witness.setdefault(T,(row,k[-2:],vals))
def summarize(v):
 vals=[t[0]for t in v]
 ok=[v for v in vals if math.isfinite(v)]
 return [len(v),len(ok)]+[sum(y<=t+1e-7 for y in vals)for t in(5,7,11.5)]+[max(ok,default=0)]
for r in read('arrest'):
 k=(r['plan'],r['pose'],float(r['decel']),r['state'],float(r['muR']))
 expected=[float(r[t]or 0.)for t in ('cases','equilibria','t5','t7','t11_5','worst_when_feasible_Nm')]
 calc=summarize(obs[k])
 assert max(abs(a-b)for a,b in zip(expected,calc))<1e-5,(k,calc,expected)
print('S62 independently matched summaries / underlying demands',len(obs),sum(map(len,obs.values())))
for pose in ('park','sizing'):
 for m in ('zero','lost','secondary','drag','jam'):
  v=[y for k,values in obs.items()if k[1:]==(pose,.05,m,.2)for y in values]
  a=summarize(v)
  print(pose,m,'count / equilibrium / 5 / 7 / 11.5 Nm / max feasible Nm',*a[:-1],round(a[-1],3))
for mode in ('zero','lost','secondary'):
 for d in (.0,.05):
  print('arm-side front, sizing only',mode,d,'UK/UR/CK/CR feasible of 18 with 7 Nm',
    *(summarize([y for y in obs[k,'sizing',d,mode,.2]if y[1]==1])[3]for k in ('UK','UR','CK','CR')))


print('Distinct load states with alternate supporting tripod',len(seen),'of',len(obs)*72//10,'max branches',max(seen.values()))
for T in (5,7,11.5):
 print(T,'Nm changes to fail / changes to pass if another equilibrium reached',flips[T,'first_pass'],flips[T,'first_fail'])
 if T in witness:
  row,ks,vs=witness[T]
  print(row,ks,'alternative reactions need Nm',[round(v,4)for v in vs])
assert len(seen)==102 and flips[5,'first_pass']==32 and flips[7,'first_pass']==2
# Example where the two surfaces almost coincide in equilibrium.
r=next(v for v in read('mass') if v['plan']=='UK' and v['pose']=='park')
x,y,h=(float(r[k]) for k in 'xyz')
e=x-24-h*.07
arm=-(e+11-187*y/245.5)/math.hypot(1,187/245.5)
print('UK reverse, RF drop, projected distance inside old edge mm',round(arm,6))
assert 0<arm<.005
