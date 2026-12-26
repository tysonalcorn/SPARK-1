# SPDX-License-Identifier: MIT
"""R51 challenge on the corrected D pod. Geometric interval separation at USB seat only."""
import math,csv
def get(p):return list(csv.DictReader(open(p,newline='')))
def emit(k,cols,rows):
 with open('results/'+k+'.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)
def point(i):return float(i['kg']),float(i['kg'])*float(i['y'])
body=next(i for i in get('ledger/pod-summary.csv')if i['side']=='D'and i['scope']=='pod')
mass,moment=point(body)
ear=[]
def screen(tag):
 arm=moment/mass-128
 for pry in [1,1.5]:
  for toe in [16,20,24]:
   f=mass*4.5*9.80665
   # This reduced sensitivity deliberately has no torsional or outward shock term
   eq=math.hypot(5000+pry*f*arm/toe,math.sqrt(3)*f)
   ear.append([tag,mass,arm,toe,pry,f,eq,11600-eq,0])
   if toe==20 and pry==1.5:print(ear[-1])
screen('parked D corrected ledger')
for p in ['parts/guide_delta','parts/port_delta','results/key-delta','results/lips-delta']:
 for i in get(p+'.csv'):
  if not i['id'].startswith('D'):continue
  m,y=point(i);mass+=m;moment+=y
screen('D48 S47')
h=get('results/EE48-hypothesis.csv')[0]
mass+=float(h['delta_kg']);moment+=float(h['kgmm_y'])
for p in ['results/moved-key-mass','results/relief-mass']:
 for i in get(p+'.csv'):
  m,y=point(i);mass+=m;moment+=y
screen('D52 S47')
emit('ear','state D_kg arm_mm toe_mm pry force_N equivalent_N margin_N release',ear)
r=[]
for arch in ('630','714'):
 b={i['id']:i for i in get('results/bounds.csv')if i['width']==arch}
 for k in ['G46_hi','G46_lo','G44_USB_grip','G44_body']:
  # Entire bounding box in front of shoulder and below its pivot.
  # Therefore global lowest Z grows monotonically for angles 0 down to -6 degrees.
  x=float(b[k]['x0'])+12.6;z=float(b[k]['z0'])-930
  assert x>0 and float(b[k]['z1'])<930
  for deg in [0,0.5,1,1.5,2,2.5,3,4,5]:
   t=math.radians(deg)
   Z=930+x*math.sin(t)+z*math.cos(t)
   for j in ['S25_sleeve','H27_key','H27_nest','S25_tail','S25_line','S25_saddle','TR_pan']:
    gap=Z-float(b[j]['z1'])
    r.append([arch,k,j,-deg,-6,Z,gap,int(gap>0),0])
 for deg in [1,1.5,2]:
  print(arch,-deg,min(v[6]for v in r if v[0]==arch and v[3]==-deg))
emit('local-separation','width moving stationary near_deg far_deg minZ gap_mm separated release',r)

