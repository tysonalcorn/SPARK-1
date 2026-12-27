# SPDX-License-Identifier: MIT
"""No LP. Use the axle phase where an unpowered RF is on the flat and the RR is at the edge.
Yaw balance imposes the same force ratio on each side. At the edge, normal N tilts against motion.
Even assigning the entire side load to RR, |T|/N must be at least tan(edge + atan(demand)).
"""
from math import hypot,sqrt
from collections import Counter
from pathlib import Path
import csv,sys
def read(p):return list(csv.DictReader(p.open()))
def limit(h,grade):
 rise=abs(h);gap=31.75;R=75
 # Two corner intersection, positive sag for the lower lip before contact.
 sag=0 if gap**2<=2*R*rise-rise**2 else R-rise/2-gap*sqrt((R/hypot(gap,h))**2-.25)
 c=1-(sag+rise)/R
 k=sqrt(1-c*c)/c
 d=grade+(.07 if h>0 else .05*hypot(1,grade))
 return 1.5*(k+d)/(1-k*d)
for h in (6.35,12.7,-6.35,-12.7):
 for g in (0,.02):
  # k_crit at best 0.65 edge. Ignore gap in the inversion. This is optimistic.
  d=g+(.07 if h>0 else .05*hypot(1,g))
  k=(.65/1.5-d)/(1+.65/1.5*d)
  R=abs(h)/(1-1/hypot(1,k))
  print('mm, grade, min edge grip RF-free, optimistic required diameter mm',h,g,round(limit(h,g),4),round(2*R,2))
  assert limit(h,g)>.65
G,S=map(Path,sys.argv[1:])
g=read(G/'landing.csv')
s=read(S/'transitions.csv')
ng=ns=0
def inc(r):return limit(float(r['rise']),float(r['grade']))
for r in g:
 if int(r['RFfree']) and int(r['trailing'])==int(r['dir']=='1'):
  assert .45<inc(r) and not int(r['grip'])
  ng+=1
for r in s:
 if int(r['RF_no_torque']):
  col='trailing_Nm' if r['heading']=='1' else 'leading_Nm'
  assert float(r['mu_edge'])<inc(r) and r[col].strip()=='infeasible'
  ns+=1
print('independently eliminated G63 / S61-C full crossings',ng,ns)
assert ns==864 and ng==96
# Count intact both-phase success at each sensitivity, ordered by signed height.
for h in (6.35,12.7,-6.35,-12.7):
 for mu in (.5,.65):
  a=[r for r in s if r['pose']=='park' and int(r['RF_no_torque'])==0 and float(r['rise'])==h and float(r['mu_edge'])==mu]
  assert len(a)==36
  peak=[max(float(r[k]) if r[k].strip()!='infeasible' else 1e6 for k in ('leading_Nm','trailing_Nm')) for r in a]
  print('S61-C folded',h,mu,'feasible of 36 at 5,12,19.52,20,60 Nm',*(sum(x<=t for x in peak)for t in (5,12,19.52,20,60)))
# Check direct hub screen incl both travel headings.
t=[r for r in g if r['RFfree']=='0' and float(r['rise'])>0]
print('intact G63 uphill phases / grip infeasible',len(t),sum(r['grip']=='0' for r in t))
for h in (6.35,12.7):
 m=min(float(r['needNm'])for r in t if r['needNm']and float(r['rise'])==h)
 assert m>7
 print('best intact uphill G63 factored phase',h,round(m,4))

