"""Digital-only independent G50 drive review. Units N, mm, kg unless marked."""
from pathlib import Path
from math import sqrt, hypot
from collections import Counter
import csv
import numpy as np
import cadquery as cq
p=Path('../G50/studies/g50/results')
def rows(s):return list(csv.DictReader((p/(s+'.csv')).open()))
def overlap(a,b):return sum(abs(t.Volume())for t in a.intersect(b).Solids())
def limits(a):
 b=a.BoundingBox();return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def cad():
 cq.Shape._bool_op.__defaults__=(False,)
 ids=[r['id']for r in rows('alternate')]
 D=dict(zip(ids,cq.Shape.importBrep(str(p/'alternate.brep')).Solids(),strict=True))
 print('alternate solids',len(D))
 for n,s in [('L',1),('R',-1)]:
  u='G'+n+'_'
  wheel,shim,ring,cap,shaft=[D[u+i] for i in ('ALEV','shim','ring','cap','shaft')]
  panel=D['W9_'+n+'_tail_door']
  ax=lambda t:sorted(x*s for x in limits(t)[1::3])
  pos=lambda t,d:t.translate((0,s*d,0))
  play=ax(ring)[0]-ax(shim)[1]
  fault=ax(cap)[0]-ax(shim)[1]
  print(u,'hub',ax(wheel),'ring',ax(ring),'end',ax(cap),'play',round(play,4),'ring lost',round(fault,4))
  for d in (0,play,fault-.01,fault,fault+.01):
   a=pos(wheel,d);b=pos(shim,d)
   print('outward, panel gap, ring hit, cap hit, journal hit',round(d,3),round(a.distance(panel),4),round(overlap(b,ring),4),round(overlap(b,cap),4),round(overlap(a,shaft),4))
  print('bore radial fit, wheel v shaft clash with 0.05 mm transverse offset',wheel.distance(shaft),round(overlap(wheel.translate((.05,0,0)),shaft),5))
  m=sum(.798 if k==u+'ALEV' else t.Volume()*{'steel':7.85,'PH':7.8,'Al':2.7}[next(w['mat']for w in rows('passive_mass')if w['id']==k)]*1e-6 for k,t in D.items()if k.startswith(u))
  print('module kg',m)
if __name__=='__main__':cad()
def dynamics():
 # Fixed rear wheels fully sliding laterally. Drive tires oppose with equal
 # and opposite longitudinal forces for zero net acceleration.
 # Test simultaneous force and torque balance, then solve limiting mu.
 g=9.80665
 def pivot(front,mu):
  a,b=front
  Y=mu*(1-a-b)
  q=Y*378/472
  return min(a,b)*.60>=q and sum(sqrt(max(0,(.60*t)**2-q*q)) for t in front)>=Y
 def lim(front):
  a,b=0.,2.
  for _ in range(50):
   m=(a+b)/2
   if pivot(front,m):a=m
   else:b=m
  return a
 host=rows('controller_mass')
 extrema=[]
 for r in rows('host_turn'):
  if float(r['mu_rear'])!=.60:continue
  i=int(r['index']);x,y,z,m=(float(r[s])for s in ('x','y','z','mass'));w=m*g
  f=(x+202)/378; t=226+10*f
  ideal=.6*f/(1-f)*236/hypot(378,236)
  assert abs(ideal-float(r['max_mu_rear']))<1e-6
  pair=[f*(1+side*y/t)/2 for side in (1,-1)]
  limit=lim(pair)
  low=max(0,(y+t-452*(1-f))/472)
  high=min(f,(y+t)/472)
  unc=min(lim((v,f-v))for v in (low,high))
  tip=(176-x)/z
  # The worst possible front corner could carry half the front axle on a suspension that guarantees equal front sharing.
  # Rear feasibility follows from the width available on the rear axle.
  assert abs(y)<226*(1-f)
  h=6.35+70-sqrt(70**2-15.875**2);lead=sqrt(h*(140-h))
  demand=1.5*w*(max(high,f-low)*lead+.07*70)*.001
  equal=1.5*w*(f*.5*lead+.07*70)*.001
  drag=1.5*((1-f)*lead/(70-h)+.07)/f
  extrema.append([ideal,limit,unc,tip,demand,equal,drag])
  if x==float(host[i]['x']) and y==float(host[i]['y']) and float(host[i]['unit'])==5:
   print(host[i]['branch'],'parked kg, f, ideal rear mu, proportional rear mu, adverse rear mu, tip g, demand Nm, with equal front share Nm, passive mu',m,*np.round([f]+extrema[-1],6))
 v=np.array(extrema)
 for j,n in enumerate(['pooled','proportional','extreme']):
  print(n,'passes at mu rear=.6',sum(v[:,j]>=.6),'of',len(v),'limits',v[:,j].min(),v[:,j].max())
 print('tip threshold g range',min(v[:,3]),max(v[:,3]),'below 0.6',sum(v[:,3]<.6))
 print('6.35 + gap worst, ideal equal sharing and rear grip',v[:,4:].max(axis=0))
 print('maximum sample torque from prior',max(float(q['demand_Nm'])for q in rows('host_lip')if q['rad']=='70'))
 print('limiting minimum grade/static front fraction at conditional mu .6',1.5*(lead/(70-h)+.07)/(.6+1.5*lead/(70-h)))
 # S49F yaw mass sensitivity, equal friction lower bound even ignoring off-center CG.
 for r in host:
  if float(r['unit'])!=5:continue
  x,z,m=(float(r[k])for k in ('x','z','kg'))
  fmin=hypot(378,236)/(236+hypot(378,236))
  xmin=378*fmin-202
  print(r['branch'],'pivot requires >= x, min x nominal with 24 mm sensitivity, tip onset there, 0.60g level max nominal x before tip at +24',xmin,xmin+24,(176-xmin-48)/z,176-.60*z-24)
  print('nominal tip speed loss over .05 s, illustrative only',(176-x)/z*g*.05)
 loss=0;wrong=0;best=0;lat=0;N=0;required=[];Tmax=[]
 for r in rows('host_brake'):
  x,y,z,m,q,P,mu=(float(r[k])for k in ('x','y','z','mass','decel','contact','friction'))
  W=m*g;F=W*(q+.02)+P;M=(F-P)*y-263*P
  f=(x+202+((F-P)*z+P*1219)/W)/378
  b=226+10*f
  L={'proportional':f*(1+y/b)/2,'extreme_L':min(f,(y+b)/472),'extreme_R':max(0,(y+b-452*(1-f))/472)}[r['load_split']]
  side=np.array([L,f-L])*W*mu
  d=np.linalg.solve(np.array([[1,1],[236,-236]]),[F,M])
  assert np.allclose(d,[float(r[k])for k in ('needL','needR')],atol=1e-6)
  required.extend(d*.07)
  if r['live']=='both':
   Tmax.extend(.07*side)
   continue
  N+=1
  i=int(r['live']=='R')
  wrong+=int(d[1-i]>1e-7)
  best+=int(side[i]>=F)
  C=side[1-i]+sqrt(max(0,side[i]**2-F**2))
  H=abs((1-2*i)*236*F-M)/378
  lat+=int(side[i]>=F and min(C,W*mu*(1-f))>=H)
 print('host unilateral cases, nonzero missing torque, translation, favorable lateral balance',N,wrong,best,lat)
 print('min, max individual L/R demand Nm, twice maximum',min(required),max(required),2*max(required))
 print('minimum and maximum available front tire torque Nm',min(Tmax),max(Tmax))
 assert len(v)==72 and N==wrong==3888 and lat==3306
if __name__=='__main__':dynamics()
