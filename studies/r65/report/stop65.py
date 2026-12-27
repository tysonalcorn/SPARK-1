# SPDX-License-Identifier: MIT
"""S60 rigid ground plane enumeration and bounded-yaw force allocation. Digital checks only."""
import csv,sys,itertools,math
from pathlib import Path
from collections import Counter
P=Path(sys.argv[1])
def rows(name):
 with (P/(name+'.csv')).open() as f:return list(csv.DictReader(f))
M={(q['architecture'],q['case']):[float(q[k])for k in ['kg','x','y','z']]for q in rows('mass')}
case=list(itertools.product(range(4),(-24,0,24),(-24,0,24),(-.10,0,.10),(-.10,0,.10)))
modes=['coast','command4','fixed4','fixed5','ideal19']
grips=[.6,.25,.08]
def interp(pos,ids,q):
 i,j,k=ids
 def area(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 a,b,c=[pos[n] for n in ids]
 d=area(a,b,c)
 if abs(d)<1e-8:return None
 return area(q,b,c)/d,area(a,q,c)/d,area(a,b,q)/d
def ground(kind,gap):
 p=[(176,245.5),(176,-245.5),(-198,245.5),(-198,-245.5)]
 p+=dict(core=[],option=[(69,206),(69,-206),(-91,206),(-91,-206)],same_station=p[:],locked_axle=[(x,206 if y>0 else -206)for x,y in p])[kind]
 h=[0]*4+[gap]*4
 usable=[]
 for lost in range(4):
  active=[n for n in range(len(p))if n!=lost]
  triples=[]
  for ids in itertools.combinations(active,3):
   if not interp(p,ids,(0,0)):continue
   def lift(pt):return sum(h[n]*t for n,t in zip(ids,interp(p,ids,pt)))
   if any(lift(p[k])>h[k]+1e-7 for k in active):continue
   c=lift((0,0))
   triples.append((ids,c,lift((1,0))-c,lift((0,1))-c))
  usable.append(triples)
 return p,usable
def vertical(p,planes,W,x,y,z,a,b):
 best=None
 for ids,h,rx,ry in planes:
  bary=interp(p,ids,(x+(rx+a)*z,y+(ry+b)*z))
  if min(bary)<-1e-9:continue
  loads=[0]*8
  for i,k in enumerate(ids):loads[k]=max(0,bary[i]*W)
  dh=max(0,h+rx*x+ry*y)
  assert abs(sum(loads)-W)<1e-6
  peak=max(loads[4:])
  if best is None or peak>best[0]:best=(peak,loads,dh)
 return best
def stop(p,res,cy,W,mu,mode,torque):
 if res is None:return (0,0)
 f=.1*W
 caps=[];yaw=0.
 for j,(x,y) in enumerate(p):
  u=mu if y<0 else .6
  cap=min(res[1][j]*u,torque/.075 if j<4 else dict(coast=0,command4=4,fixed4=4,fixed5=5,ideal19=19)[mode]/.05)
  if j>=4 and mode.startswith('fixed'):
   f-=cap;yaw+=cap*(y-cy)
  else:caps.append((y-cy,cap/1.5))
 if f< -1e-6 or sum(t for y,t in caps)<f-1e-6:return (0,0)
 def end(order):
  r=f;z=yaw
  for y,t in order:
   z+=min(t,r)*y;r=max(0,r-t)
  return z
 return 1,int(end(sorted(caps))<1e-5 and end(sorted(caps,reverse=True))> -1e-5)
b={(r['layout'],r['case'],float(r['mu_right']),r['brake']):[int(r[k])for k in ['n','eq','force','balanced']]for r in rows('braking')}
verified=0
for r in rows('contact'):
 kind,posture,gap=r['layout'],r['case'],int(float(r['gap']))
 p,planes=ground(kind,gap)
 m,x,y,z=M['core'if kind=='core'else'option',posture];W=m*9.80665
 a=[]
 for lost,dx,dy,ax,ay in case:
  t=vertical(p,planes[lost],W,x+dx,y+dy,z,ax,ay)
  a.append((lost,dy,ax,ay,t))
 ok=[t for *_,t in a if t]
 eq=len(ok)
 assert eq==int(r['eq']) and len(a)==int(r['n'])
 jm=max(t[0]+W*t[2]/2 for t in ok)
 assert abs(jm-float(r['max_E2']))<1e-5,(jm,r)
 if kind in ('option','core') and posture=='sizing':
  print(kind,gap,'mm',eq,'of',len(a),'equilibria, peak backup demand with 2 mm energy proxy N',round(jm,3))
 if gap not in (0,6):continue
 c=[(dy,t)for _,dy,ax,ay,t in a if abs(ax)==.1 and ay==0]
 def trial(mu,mode,torque):
  d=[stop(p,t,y+dy,W,mu,mode,torque)for dy,t in c]
  return [len(c),sum(bool(t)for dy,t in c),sum(i[0]for i in d),sum(i[1]for i in d)]
 for mu,mode in itertools.product(grips,modes):
  e=trial(mu,mode,19)
  assert b[kind,posture,mu,mode]==e,(kind,posture,mu,mode,e,b[kind,posture,mu,mode])
  verified+=len(c)
 if kind=='option' and posture=='sizing':
  print('sizing, 6 mm. Balanced of 72 with live main wheel cap in Nm. Backup modes',*modes)
  for mu in grips:
   for tq in [0,2,4,8,12,19]:
    print('grip',mu,'Nm',tq,*[trial(mu,k,tq)[-1]for k in modes])
  print('one active backup at most N at 5 Nm',5/.05,'vs target N',round(.1*W,3))
  print('maximum active backups in 72 stops',max(sum(i>1e-7 for i in t[1][4:])for _,t in c if t))
print('replayed',len(rows('contact'))*len(case),'ground cases and',verified,'force cases across',len(b),'comparison groups')
print('Ground contacts are idealized. No passive torque, stopping time or independent holding is established.')

