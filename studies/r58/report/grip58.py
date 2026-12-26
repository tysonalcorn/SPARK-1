"""Four driven contacts, alternative pivot axes. Identical grade, CG offsets, drive and tire assumptions.
Solve two-dimensional force feasibility by convex clipping. No machine commands."""
from itertools import product
from math import sqrt,hypot
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
 from catch import *
ph={'front':(0,1),'rear':(2,3),'LF':(0,),'RF':(1,),'LB':(2,),'RB':(3,)}
bias=list(product((-24,0,24),repeat=2))
near=[(0,0),*product((-24,24),repeat=2)]
f_lim=.167*(7360/247)*.65*7.6/.070
def solve(side,dx,dy,step,tau,mu=.60,grade=0,brake=(),raw=False):
 # Positive x forward and y toward LF. Elevation in mm and forces in N.
 if side:
  adj=beam if raw else total([beam,adjust])
  mass,x,y,z=cg(total([placed,skin,adj]))
  Pm=m0 if raw else ms
  Px=rx if raw else mx
 else:
  mass,x,y,z=cg(total([placed,receiver,transverse,*([]if raw else [skin])]))
 gn=9.80665/hypot(1,grade);w=mass*gn
 x+=dx;y+=dy
 L=w*(1+y/236)/2;R=w-L
 active=ph.get(step,())
 h=6.35 if active else 0
 th=h+70-sqrt(4900-(31.75/2)**2)
 if active and min(active)>=2:x-=(z-70)*h/378
 c=[1-th/70 if i in active else 1 for i in range(4)]
 s0=[sqrt(1-t*t)for t in c]
 X=[j+70*t for j,t in zip((176,176,-202,-202),s0)]
 Z=[h if i in active or (i<2 and active and min(active)>=2)else 0 for i in range(4)]
 d=.07+grade if active else -.05*9.80665/gn-grade
 def constraints(f,g):
  u=(f,g,L*d-f,R*d-g)
  pitch=w*(x-z*d)+sum(i*j for i,j in zip(Z,u))-X[2]*L-X[3]*R
  if side:
   lhs=gn*Pm*(Px+45-(rz-47)*(grade if active else d))+tau*1000
   vl=(lhs+(Z[0]-47)*u[0]+(Z[2]-47)*u[2]-(X[2]+45)*L)/(X[0]-X[2])
   vr=(pitch-(X[0]-X[2])*vl)/(X[1]-X[3])
  else:
   rhs=270*L-202*R-gn*mw*(my+34)-tau*1000
   vl=(202*pitch+(X[1]-X[3])*rhs)/(202*(X[0]-X[2])+270*(X[1]-X[3]))
   vr=(270*vl-rhs)/202
  for i,v in enumerate((vl,vr,L-vl,R-vr)):
   N=c[i]*v-s0[i]*u[i]
   F=(s0[i]*v+c[i]*u[i])*(1 if active else -1)
   m=mu[i%2] if isinstance(mu,tuple) else mu
   yield from (N-5,F,m*N-1.5*F,f_lim-1.5*F)
   if i in brake:yield 1.e-7-F
 poly=[(-500.,-500.),(500.,-500.),(500.,500.),(-500.,500.)]
 for n,i,j in zip(constraints(0,0),constraints(1,0),constraints(0,1)):
  p=[];a,b=poly[-1];c0=n+(i-n)*a+(j-n)*b
  for r,t in poly:
   q=n+(i-n)*r+(j-n)*t
   if (q<0)!=(c0<0):
    u=c0/(c0-q)
    p.append((a+(r-a)*u,b+(t-b)*u))
   if q>=0:p.append((r,t))
   a,b,c0=r,t,q
  if not p:return 0
  poly=p
 return 1
grid=list(product(bias,ph,(-2,0,2)))
for side in [True,False]:
 print('side S53'if side else 'rear G55')
 if side:
  p=sum(solve(side,*off,step,tau,raw=True)for off,step,tau in product(near,ph,(-2,-1,0,1,2)))
  assert p==150
  print('S53 source grid at 5 offsets /150',p)
 else:
  d0=rows(g,'drive_summary')
  for grade in [0,.02]:
   q=one(d0,case='placed',mode='rocker',h=6.35,gap=31.75,grade=grade,mu=.6,binding=0)
   score=sum(solve(side,*off,step,tau,grade=grade,raw=True) for off,step,tau in grid)
   assert score==int(q['pass_count'])
   print('G55 source at grade',grade,'/162',score)
 for grade in [0,.02]:
  def score(mu):return sum(solve(side,*off,step,tau,mu,grade)for off,step,tau in grid)
  lo,hi=0.,1.
  for _ in range(15):
   m=(lo+hi)/2
   if score(m)==len(grid):hi=m
   else:lo=m
  assert score(hi)==len(grid)
  emit('same 162, grade, at .60, at .75, grip required all',grade,score(.60),score(.75),hi)
 for slope in (0.,.02):
  def free(t):
   return sum(solve(side,*off,step,k,.60,slope)for off,step,k in product(bias,ph,(-t,t)))
  if free(0.)==108:
   lo,hi=0.,32.
   assert free(hi)<108
   for _ in range(15):
    x=(lo+hi)/2
    if free(x)==108:lo=x
    else:hi=x
   emit('grade, maximum symmetric pivot disturbance robust to all 54 (Nm), lower and upper bound',slope,lo,hi)
  else:emit('grade, fails at zero pivot disturbance (passed of 54)',slope,free(0.)//2)
 for loss in [((0,3),(1,2)),((1,3),)]:
  for friction in [[(.6,.6)],[(.2,.6),(.6,.2)]]:
   A=[solve(side,*off,'',t,u,.02,j)for off,t,j,u in product(bias,(-2,0,2),loss,friction)]
   print('diagonal' if len(loss)==2 else 'arm side off','uniform' if len(friction)==1 else 'split','0.05g plus 2%',sum(A),'/',len(A))
print('Optimistic individual tire force trim, 1.5 reserve, both passive stops free. No roller drag, slip transient or brake architecture qualification.')



# Rear pair at the edge. Sum forces across each axle and relax all side and pivot conditions.
dim=one(rows(s,'mass'),pose='park_test',case='placed',unit=5.,extra=0)
w,x,z=map(float,[dim['kg'],dim['x'],dim['z']])
xc=x-24.-(z-70)*6.35/378
co=(sqrt(70**2-(31.75/2)**2)-6.35)/70
si=sqrt(1-co**2)
L=378-70*si
R=(176-xc+.09*(z-6.35))/L
def rcap(mu):return ((mu/1.5)*co-si)/(co+mu/1.5*si)
def totalcap(mu):return R*rcap(mu)+(1-R)*mu/1.5
lo,hi=0.,2.
for _ in range(40):
 m=(lo+hi)/2
 if totalcap(m) < .09:lo=m
 else:hi=m
shift=(R-(.4-.09)/(.4-rcap(.6)))*L
check=rows(s,'boundary')
for r in check:
 if r['moment']=='free':eq([float(r['minimum_mu']),float(r['forward_delta_mm'])],[hi,shift])
emit('unconstrained rear, load fraction, available normalized effort, required, minimum grip, necessary forward mm, kg m',R,totalcap(.60),.09,hi,shift,shift*w/1000)

