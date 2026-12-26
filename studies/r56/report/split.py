"""Adverse point-contact bounds only. Ask what could remain inside S48 with independently supported catches."""
from pathlib import Path
from csv import DictReader
from math import sin,cos,atan2,acos,hypot
def rows(p):
 with Path(p).open() as f:return list(DictReader(f))
A=rows('../G52/studies/g52/results/weights.csv')
B=rows('../L30/base52.csv')
def condition(t,p):
 m,x,y,z=[float(t[k])for k in ('kg','x','y','z')]
 y+=p*1000/m
 # At least this far past the current point for each failure. Positive toward left.
 def normal(s,c):
  return atan2(s*197-c,-384)-s*acos(29.36875/hypot(384,s*197-c))
 def margin(s,c):
  a=normal(s,c)
  return (182-x-24-.02*z)*cos(a)+(c-y-s*24)*sin(a)-22.2*1219/(m*9.80665)
 def solve(s):
  lo,hi=-100,100
  assert s*margin(s,lo)<0<s*margin(s,hi)
  for _ in range(55):
   mid=(lo+hi)/2
   if s*margin(s,mid)<0:lo=mid
   else:hi=mid
  return (lo+hi)/2
 ry,ly=solve(-1),solve(1)
 assert ly>ry
 return ry,ly,ly-ry,min(margin(-1,-5),margin(1,-5))
print('pose, assumed drive kg each, shift kg m, FR needs Y below, FL above, min split and current worst margin mm')
for group,ts in [('L29',[t for t in A if t['head']=='S50A-L29'and t['kit']=='two'and t['electric']=='52_future' and t['unit']=='5.0']),('L30',[t for t in B if t['variant']=='L30+bus' and t['electric']=='52_fixed'])]:
 for t in ts:
  if t['case']!='reach500':continue
  for p in [0,.75,2]:
   print(group,t['unit'],p,*[round(k,3)for k in condition(t,p)])

