"""S47 aggregate accounting. Keep price, source, fitted mass and engineering reserves separate."""
from pathlib import Path
from math import *
import numpy as np,csv,zipfile,sys
def read(p):return list(csv.DictReader(open(p,newline='')))
def wr(tag,s,a):
 with open('results/'+tag+'.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(s.split());w.writerows(a)
def v(r):
 return (float(r['kg']) if 'kg'in r else float(r['delta_g'])/1000)*np.array([1]+[float(r[k] if k in r else r[k+'_mm'])for k in 'xyz'])
def cg(u):return [u[0],*(u[1:]/u[0])]
def delta(p,keep=lambda r:True):return sum(v(r) for r in read(p) if keep(r))
def primary(joint=90):
 r=next(r for r in read('parts/electrical-totals.csv')if int(r['joint_mm'])==joint)
 return v(dict(r,kg=r['S46D_kg']))
w=read('ledger/poses.csv')
h=delta('parts/head.csv'); wg=delta('parts/guide_delta.csv')+delta('parts/port_delta.csv')
wg2=delta('results/key-delta.csv'); blush=delta('results/lips-delta.csv')
cheek=delta('results/lips-delta.csv',lambda r:r['id']=='S46_return')
gc=delta('cable/mass.csv')
assert abs(h[0]-.024402)<.00001 and abs(wg[0]+.0007154)<1e-6 and abs(gc[0]-.155957)<1e-6
u=delta('parts/payload.csv')-delta('parts/cart_mass.csv',lambda r:r['id'].startswith('D'))-delta('parts/port_delta.csv',lambda r:r['id'].startswith('D'))
steps=[];poses=[];loads=[]
for tag,start,actions in [('630',primary(),[('L25 stationary',h),('C47 two guides',gc),('return only',cheek)]),('714',v(w[0]),[('guide and ports',wg),('L25 stationary',h),('secondary stops',wg2),('cover and return',blush)])]:
 z=np.zeros(4)
 for title,a in [('loaded parent',start)]+actions:
  z+=a
  steps.append([tag,title,*a,*cg(z),0])
 print(tag,cg(z))
 cases=[('park',z),('3kg wheels',z-8*np.array([1,-13,0,67.5])),('7kg wheels',z+8*np.array([1,-13,0,67.5]))]
 if tag=='714':
  cases+=[('EE48 interference study',z+u)]
  for r in w[1:8]:cases.append((r['pose'],v(r)+z-start))
 else: cases.append(('80 root comparison',z+primary(80)-start))
 for label,m in cases:
  kg,x,y,t=cg(m);f=(x+202)/378;r=(236-y)/472
  poses.append([tag,label,kg,x,y,t,110-kg,f,r,2*max(0,f+r-1)/hypot(1/189,1/236),0])
  for model,frac in [('split',f*r),('front right maximum',min(f,r))]:
   for drag in [.055,.07]:
    for d in [.25,1]:
     nm=1.5*kg*9.80665*(sqrt(6.35*(135-6.35))/1000*frac+.0675*drag*d)
     loads.append([tag,label,model,frac,drag,d,nm,23.6-nm,nm/(.0675*kg*9.80665*frac),0])
wr('signed','width operation delta_kg kgmm_x kgmm_y kgmm_z after_kg x y z release',steps)
wr('loaded','width case kg x y z gap110_kg front_share right_share loss_FR_mm_before_backup release',poses)
wr('corner','width case allocation share drag drag_fraction Nm margin_Nm mu_factored release',loads)
wr('EE48-hypothesis','label delta_kg kgmm_x kgmm_y kgmm_z release',[['replacement-only',*u,0]])
if '--envelope' in sys.argv:
 from common import bbox,load
 from OCP.BRepBndLib import BRepBndLib
 from OCP.Bnd import Bnd_Box
 def box(t):
  b=Bnd_Box();BRepBndLib.AddOptimal_s(t.wrapped,b,False,False)
  return b.Get()
 drows=[];proj=[]
 for tag,suffix in [('630','-narrow'),('714','')]:
  H=load(Path('results/S47'+suffix+'.zip').read_bytes())
  h={k:box(t)for k,t in H.items()if k not in ('D24_exclusion','S25_dummy')}
  for k,b in h.items():drows.append([tag,k,*b])
  print(tag,[min(a[j]for a in h.values())for j in range(3)],[max(a[j+3]for a in h.values())for j in range(3)])
  for a in (-10,-5,-2,0,2,5,10):
   sn,cs=sin(radians(a)),cos(radians(a))
   points=[(sn*b[i]+cs*b[j],k)for k,b in h.items()for i in (0,3)for j in (1,4)]
   lo,lk=min(points);hi,hk=max(points)
   for clear in [812.8,900]:
    proj.append([tag,a,clear,lk,lo,hk,hi,hi-lo,(clear-hi+lo)/2,clear/2-max(abs(lo),hi),clear/2-max(abs(lo),hi)-25,0])
 wr('bounds','width id x0 y0 z0 x1 y1 z1',drows)
 wr('doors','width yaw_deg opening_mm left_id left_mm right_id right_mm span_mm recentered_mm fixed_mm fixed_less25_mm release',proj)

