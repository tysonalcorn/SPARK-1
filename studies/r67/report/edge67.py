# SPDX-License-Identifier: MIT
"""Torque needed to remain at a sharp edge, no request to complete a crossing.
Sum both axles. Ignore roll, yaw, normal and friction limits. Thus a necessary lower bound only.
"""
import csv,sys
from pathlib import Path
from math import copysign,sqrt,hypot
from collections import defaultdict
S=Path(sys.argv[1])
def read(n):
 with (S/(n+'.csv')).open()as f:return list(csv.DictReader(f))
mass={(r['plan'],r['pose']):list(map(float,(r['kg'],r['x'],r['z']))) for r in read('mass')}
def lower(r):
 m,x,z=mass[r['plan'],r['pose']]
 d,h,phase,g=map(float,(r['heading'],r['rise'],r['phase'],r['grade']))
 W=m*9.80665/hypot(1,g)
 R=75.;gap=31.75
 # Intersection of the two radius-R circles centered on the gap corners
 span=hypot(gap,h);lift=sqrt(R*R-.25*span**2)
 drop=max(0,R-abs(h)/2-gap*lift/span) if sqrt((2*R-abs(h))*abs(h))<gap else 0.
 assert abs(drop-float(r['sag']))<1e-6
 c=1-(abs(h)+drop)/R;s=copysign(sqrt(1-c*c),h)
 front=(d>0) != bool(phase)
 a=176 if front else -198;b=-198 if front else 176
 xe=d*a+R*s;xf=d*b;ze=max(0,h);zf=phase*h
 # With edge horizontal H, vertical V = A+B H by moment balance.
 A=W*(d*x-z*g-(z-R)*phase*h/374+zf*g-xf)/(xe-xf)
 B=(ze-zf)/(xe-xf)
 # Edge tangent E = c H+s V = alpha H+s A; flat tangent F = W g-H.
 # |E+alpha F| <= peak*(number_edge + |alpha| number_flat).
 alpha=c+s*B
 ne=nf=2
 if r['fault']!='intact':
  ne-=front;nf-=not front
 return 1.5*.075*abs(s*A+alpha*W*g)/(ne+abs(alpha)*nf)
out=defaultdict(list)
for r in read('edgeHold'):
 b=lower(r)
 if r['eq']=='1':assert float(r['Nm'])>=b-1e-5,(r,b)
 out[r['plan'],r['pose'],abs(float(r['rise'])),r['fault']].append((r,b))
print('Lower bound in Nm including 1.5 multiplier. Unrestricted force sharing, no extra catch, specified static edge poses.')
for k,v in sorted(out.items()):
 if k[-1] not in ('intact','RF_free'):continue
 vals=[b for r,b in v]
 print(*k,'n',len(v),'bound %.3f..%.3f'%(min(vals),max(vals)),'above 5/7/11.5',*[sum(b>lim for b in vals)for lim in (5,7,11.5)],'5 Nm feasible in full input',sum(int(r['static5'])for r,b in v))
print('First-phase UK park, forward +2% grade, friction 0.60 flat / 0.65 edge')
for k,v in sorted(out.items()):
 if k[:2]!=('UK','park') or k[-1] not in ('intact','RF_free'):continue
 for r,b in v:
  if (r['heading'],r['phase'],r['grade'],r['muLip'])==('1','0','0.02','0.65'):
   print(k[-1],r['rise'],'relaxed %.3f'%(b),'full',('%.3f'%float(r['Nm']))if r['eq']=='1'else 'no equilibrium')

