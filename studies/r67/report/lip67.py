# SPDX-License-Identifier: MIT
"""Rigid wheel vertical clearances at one straddle pose. No operational prediction."""
import sys, csv
from pathlib import Path
from math import sqrt
S,G=map(Path,sys.argv[1:])
def table(d,n):
 with (d/(n+'.csv')).open() as f:return list(csv.DictReader(f))
R=75.; span=374.; gap=31.75; d=55.
assert d>gap and d>sqrt(R**2-(R-12.7)**2)
print('Axles 176/-198 mm, primary radius 75 mm. Low tire plane contact %.2f mm from gap.'%(d-gap))
print('positive clearance above higher floor, negative nominal overlap. millimetres.')
for tag in ('UR','CR','T4'):
 rows=table(G,'four') if tag=='T4' else table(S,tag+'-lower_index')
 count=0
 for row in sorted(rows,key=lambda r:r['id']):
  i=row['id']
  if not i.endswith(('_CF20','_wheel')):continue
  if tag=='T4':x,_,z,X,_,Z=map(float,row['bounds'].split())
  else:x,z,X,Z=(float(row[q])for q in ('x','z','X','Z'))
  xx=(x+X)/2;zc=(z+Z)/2
  if abs(X-x-Z+z)>.01 or z<1:continue
  if tag!='T4' and not i.endswith('_CF20'):continue
  count+=1
  s=abs(xx-(176 if xx>0 else -198))
  def clr(h):
   sine=h/span;c=sqrt(1-sine*sine)
   # Rim nadir remains over the high surface after pitch
   assert s*c+(R-zc)*sine>d
   return z+(R-zc)*(1-c)+s*sine-h
  a,b=0.,20.
  for _ in range(55):
   t=(a+b)/2
   if clr(t)<0:b=t
   else:a=t
  print('%s %-12s inset %.3f radius %.2f first touch %.3f at 6.35/12.7 %.3f %.3f'%(tag,i,s,zc-z,a,clr(6.35),clr(12.7)))
  assert clr(12.7)<0 and (clr(6.35)<0)==(tag=='T4')
  if tag=='T4':
   # Move the backup axis upward, same radius. Vertical gain projected along floor normal.
   print('  flat gap for zero overlap at 12.7, without tolerances %.3f'%(z-clr(12.7)/sqrt(1-(12.7/span)**2)))
 assert count==4

