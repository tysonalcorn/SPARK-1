# SPDX-License-Identifier: MIT
"""Three surviving table ties. Signed force balance and closed form over continuous azimuth."""
from pathlib import Path
from math import fsum,hypot,sin,cos,radians,atan2,degrees
from collections import defaultdict
import sys,csv
p=Path(sys.argv[1])
def read(n):return list(csv.DictReader((p/(n+'.csv')).open()))
mass={r['case']:tuple(float(r[k])for k in ['kg','mx','my','mz'])for r in read('mass58')}
s=read('table_faults')
u=mass['upper_K39']
W=u[0]*9.80665
def disp(k):
    return [(u[i]+(mass['D2_reach'][i]-mass['D2'][i])*(k=='reach'))/u[0]for i in range(1,4)]
coeff=lambda k: (1 if k[1]=='F'else -1,1 if k[0]=='L'else -1)
def radius(m,z):
    return dict(gravity=0,horizontal_support_screen=.1*(z-233),door_only=22.2*(1100-233)/W)[m]
def close(x,y):assert abs(x-float(y))<1e-5
values=defaultdict(list)
for r in s:
    h=r['missing']
    i,j=coeff(h)
    a=radians(float(r['force_heading_deg']))
    x,y,z=disp(r['pose'])
    d=radius(r['event'],z)
    x+=d*cos(a);y+=d*sin(a)
    close(x,r['effective_x_mm']);close(y,r['effective_y_mm'])
    # With one seat absent, the shares for its two neighbors are its row and column totals.
    reactions={}
    for k in ('RB','LB','RF','LF'):
        dx,dy=coeff(k)
        R=0 if k==h else W/2*(1+i*x/92)if dx==i else W/2*(1+j*y/140)if dy==j else -W/2*(i*x/92+j*y/140)
        close(R,r[k+'_N']); reactions[k]=R
    close(sum(reactions.values()),W)
    close(max(0,-min(reactions.values())),r['required_down_N'])
    values[r['pose'],r['event']].append(float(r['required_down_N']))
print('S58-R table seat projections reproduced:',len(s))
print('Station arms 92/140 mm, load height datum 233 mm. Units N. No bolt or braked-wheel credit.')
for k,peak in sorted(values.items()):
    x,y,z=disp(k[0]);d=radius(k[1],z)
    worst=W/2*(abs(x)/92+abs(y)/140+d*hypot(1/92,1/140))
    assert max(peak)<=worst+1e-6
    print(*k,'sampled %.3f continuous %.3f'%(max(peak),worst))
print('RF absent, LB hold-down, most adverse azimuth %.3f degrees'%(degrees(atan2(-1/140,1/92))%360))

