# SPDX-License-Identifier: MIT
from pathlib import Path
from math import sqrt,pi,cos,sin,hypot
from collections import Counter,defaultdict
import csv,sys
def read(p,n):
 with (p/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def eq(a,b,tol=1e-5):assert abs(float(a)-float(b))<tol,(a,b)
s=Path(sys.argv[1])
def get(n):return read(s,n)
# Solve axle height consistency via direct fixed point iteration, no call to source solver.
def surface(x,r,h,g):
 def z(d):
  if d<=0:return r
  return (r*r-d*d)**.5 if d<=r else -1e5
 return max(z(x+g/2),z(g/2-x)+h)
def room(a,h,g,dr):
 w=0.
 for _ in range(14):
  c=sqrt(1-w*w)
  front=surface(a+187*c,75,h,g)
  rear=surface(a-187*c,75,h,g)
  w=(front-rear)/374
 eq(w,(surface(a+187*c,75,h,g)-surface(a-187*c,75,h,g))/374)
 return (front+rear)*.5-40.5*c+dr*16*w-surface(a+16*dr*c+40.5*w,32.5,h,g)
Z={}
for row in get('clash'):
 key=tuple(map(float,[row['direction'],row['rise'],row['gap']]))
 dr,h,g=key
 y=[room(j/2,h,g,dr)for j in range(-540,541)]
 eq(min(y),row['min_mm']);eq(sum(t< -1e-7 for t in y),row['contact_or_lift'])
 Z[key]=min(y)
print('S59 ideal roller clearance, mm. 31.75 mm gap. Rows both directions, 1081 positions each.')
for h in (-12.7,-6.35,0,6.35,12.7):print(h,*(round(Z[d,h,31.75],4)for d in (1,-1)))
V=get('force')
for r in V:
 f=max(float(r[i])if r[i]!='impossible'else 1e5 for i in ('first','second'))
 eq(f<=12,r['S3']);eq(f<=36.1,r['peak'])
for case in ('reach','sizing'):
 for loss in ('0','1'):
  rows=[r for r in V if r['case']==case and r['RF_zero']==loss]
  print('Torque envelopes and positive helper clearance at peak',case,loss,len(rows),
        sum(int(r['S3'])for r in rows),sum(int(r['peak'])for r in rows),
        sum(int(r['peak'])for r in rows if Z[float(r['direction']),float(r['rise']),31.75]>=0))
# RF physically absent. Upper bound on RB normal for independent straight braking.
# Sum of lambda on all supports equals projected forward fraction minus left fraction.
# LB contributes -1, LF and RB zero, left passive negative, right passive positive.
# Required positive lambda implies minimum right passive load from rigid moments alone.
T={r['case']:r for r in get('totals')}
q=T['reach'];x,y,z,m=[float(q[i]) for i in ('x','y','z','kg')]
W=m*9.80665;X=x+24+.1*z;Y=y-24
a=(5+198)/374-(243-218.5)/486
right=(243-Y)/486
rload=W*right
minimum=max(0,(X+198)/374+right-1)*W/a
rear=rload-minimum*(243+218.5)/486
f=.15*rload
print('Reach +24,-24 and 0.10g RF missing, min right roller N / upper bound RB N / factored brake N / Nm',
      *(round(v,4)for v in (minimum,rear,f,.075*f)))
co=get('coupled')
for r in co:
 if r['case']=='reach' and r['loss']=='RF' and float(r['dx'])==24 and float(r['dy'])==-24 and float(r['ax'])==.1:
  eq(f,r['factored_R']);assert rear<0 and not int(r['active_ideal'])
  print('muR, static, ideal feasibility',r['muR'],r['static'],r['active_ideal'])
for mode in ('mount_nut','flange','aux','aux_top'):
 p=[r for r in get('access') if r['mode']==mode];print(mode,'late blocked',sum(int(t['hits'])>0 for t in p),'/',len(p))
for mode in ('nut','hex'):
 p=[r for r in get('up_late')if r['tool']==mode];print('reversal',mode,'blocked',sum(int(t['clashes'])>0 for t in p),'/',len(p))
for z in (-1.,0.,1.):
 p=[r for r in get('approach')if float(r['dz'])==z]
 print('Shift mm, poses, early and late hit poses',z,len(p),sum(int(i['early_hits'])>0 for i in p),sum(int(i['complete_hits'])>0 for i in p))
P=get('one_corner')
for k in ('low','high'):
 def usd(r):return float(r['scope_USD_'+k]) if r['scope_USD_'+k]!='TBD' else 0
 # Only sum rows with a known reference, proxy or illustrative allowance. All others remain open.
 per=sum(usd(r)for r in P if r['scope']=='corner')
 shared=sum(usd(r)for r in P if r['scope']=='shared')
 first=per+next(usd(r) for r in P if r['id']=='A')*(864/106-1)
 group=4*per+shared
 C={r['scope']:r for r in get('cost')}
 eq(first,C['first unit full stock']['one_'+k],.00501)
 eq(group,C['drive plus passive pair ref,proxy,allowance']['system_'+k],.00501)
 print('K400 reference + proxies + shop USD',k,'allocated corner, first cash, four + passive pair',round(per,2),round(first,2),round(group,2))
print('Unpriced corner and shared groups',sum(r['basis']=='open'for r in P))
print('Independent brake volume conflicts and stations',len([i for i in get('brake_envelope')if float(i['common_mm3'])>1e-4]),len(set(r['wheel']for r in get('brake_envelope'))))
print('Capture straps kg',round(sum(float(t['delta_kg']) for t in get('guard_mass')),4))

# In the optimistic limit of independently controlled normal forces and no minimum preload,
# find the earliest helper station that balances a given lost wheel AND brakes.
b=(243+218.5)/486
for mu in (1.,.6,.25,.20,.08,0):
 # 0 here labels the separate zero-braking, static geometry-only lower bound.
 if mu and mu<=.15:print('Right grip',mu,'fails even before helper unloading');continue
 frac=.15/mu if mu else 0.
 delta=(24+.10*z)
 k=374*b/(right*(1-frac))
 lf=-198+374*(1-b)+k*max(0.,(x+delta+198)/374+right-1)
 rb= 176-374*(1-b)-k*max(0.,(176-x+delta)/374+right-1)
 print('Right grip or geometry alone',mu,'helper X lower RF loss / upper RB loss mm',round(lf,3),round(rb,3))
# Shaft tie stacks. Note the two variants and hardware allowance.
for rows in (get('up_late'),get('guard_lag')):assert len(rows)>0
for layer in (0,1.6):
 for length in (65,70):
  print('M6 length, washer, available protrusion before tolerance mm',length,layer,round(length-50.8-6.35-6-layer,3))
print('Reversed bolts and washers mass delta kg',round(sum(float(q['delta_kg'])for q in get('up_mass')),4))

