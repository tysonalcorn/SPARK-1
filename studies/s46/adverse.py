# SPDX-License-Identifier: MIT
"""Challenge assumed tire load sharing and vehicle-centred doorway clearance."""
from math import sqrt,cos,sin,radians
from csv import DictReader,writer
from itertools import product
r=lambda file: list(DictReader(open(file+'.csv')))
def save(name,head,lines):
 with open('results/'+name+'.csv','w',newline='')as f:
  w=writer(f);w.writerow(head.split());w.writerows(lines)
ask=[];path=[];limits=[];env=r('results/index');variants=r('traction/parts')
for a in r('traction/stability'):
 if a['model']!='as_adjusted' or float(a['added_growth_kg']):continue
 t=a['variant']
 m,F,R=map(float,(a['gross_kg'],a['front_fraction'],a['right_fraction']))
 W=m*1.5*9.80665
 torq=lambda f:W*(f*sqrt(.135*.00635-.00635**2)+.055*.0675)
 for label,f in [('balanced',F*R),('lower_plus1pct',max(0,R+F-1)+.01),('positive_witness',.43),('upper_minus1pct',min(F,R)-.01)]:
  g=[f,F-f,R-f,1-F-R+f]
  assert min(g)>0 and abs(sum(g)-1)<1e-9
  ask.append([t,label,*g,torq(max(g)),23.6-torq(max(g)),0])
 for g in [.055,.07]:
  f=(23.6/W-g*.0675)/sqrt(.135*.00635-.00635**2)
  limits.append([t,g,f,torq(.43)+W*.0675*(g-.055),0])
 boxes=[tuple(float(q[k])for k in 'x0 y0 x1 y1'.split()) for q in env]+[tuple(float(q['bounds'].split()[j])for j in (0,1,3,4))for q in variants if q['variant']==t]
 for deg in [-10,-5,-2,0,2,5,10]:
  c,s=cos(radians(deg)),sin(radians(deg))
  ys=[x*s+y*c for b in boxes for x,y in product(b[::2],b[1::2])]
  n=[x*s+y*c for x,y in product([min(b[0]for b in boxes),max(b[2]for b in boxes)],[min(b[1]for b in boxes),max(b[3]for b in boxes)])]
  path.append([t,deg,(min(n)+max(n))/2,406.4-(max(n)-min(n))/2,406.4-max(map(abs,n)),406.4-max(map(abs,ys)),0])
save('reaction','layout challenge FR FL RR RL worst_Nm headroom_Nm release',ask)
save('limits','layout drag max_allowed_corner_fraction demand_43_Nm release',limits)
save('doorway','layout yaw_deg projection_centre_mm centred_each_mm axis_rectangle_mm axis_individual_boxes_mm release',path)
print(ask[6],path[13])

