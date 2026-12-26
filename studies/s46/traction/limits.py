# SPDX-License-Identifier: MIT
"""Recompute moment demands, energy screens and conditional motions. Standard library only."""
import csv,math,itertools,collections
def read(n):return list(csv.DictReader(open(n+'.csv')))
def wr(n,h,r):
 with open(n+'.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(r)
S=read('stability');Q=read('parts');L=[];anchors=[]
for a in S:
 if a['model']!='as_adjusted':continue
 m,x,y,z=[float(a[k])for k in ['gross_kg','x','y','z']]
 tag=a['variant'];growth=float(a['added_growth_kg'])
 for grade,N in [(0,0),(.01,0),(.01,22.2)]:
  for sx,sy in itertools.product([-1,1],repeat=2):
   # Worst cardinal load component directed at the missing corner. Uniform grade aligned per component.
   u=(sx*(x+13)+grade*z+N*1016/(9.80665*m))/189;v=sy*y/236
   frac=1.5*(1+u)*(1+v)/4
   miss=(u+v)/math.hypot(1/189,1/236)
   F=m*9.80665*1.5
   drag=.055*.0675*F;torque=F*frac*math.sqrt(2*.0675*.00635-.00635**2)
   L.append([tag,growth,grade,N,sx,sy,frac,miss,torque+drag/4,torque+drag,23.6-torque-drag])
 if growth:continue
 # No through-bolts included. This detects the need for positive restraining moments before design.
 aft=tag=='aft';X,Y,Z=[float(a[k])for k in ['inX','inY','inZ']]
 e=(-257-X)if aft else (Y-127)
 span=83 if aft else 16
 pk=float(a['allocated_kg']);M=pk*9.80665*e/1000
 moving=[p for p in Q if p['variant']==tag and not p['id'].startswith('fixed')]
 g=sum(float(p['kg'])for p in moving);i=0 if aft else 1
 cg=sum(float(p['kg'])*float(p['center'].split()[i])for p in moving)/g
 remain=cg+443 if aft else (367 if tag=='flat' else 275)-cg
 for loss in [-1,0,1]:
  ecc=0 if not loss else abs(Y-loss*118)if aft else abs(X-(-201 if loss<0 else 221))
  anchors.append([tag,loss,pk,e,M,1000*M/span,pk*9.80665*ecc/1000,g,remain])
wr('contacts','variant growth_kg grade contact_N corner_sx corner_sy reaction_fraction missing_mm share_Nm one_Nm one_margin_Nm',L)
wr('receiver','variant surviving_support_0both module_kg beyond_toe_mm prying_Nm pair_tension_lower_bound_N single_frame_offset_Nm moving_kg max_unsupported_stroke_mm',anchors)
for tag in ['aft','flat','edge']:
 print(tag)
 for grade,n in [(0,0),(.01,0),(.01,22.2)]:
  t=[r for r in L if r[0]==tag and r[1]==0 and r[2]==grade and r[3]==n]
  print(grade,n,max(v[-2]for v in t))
E=collections.defaultdict(list)
for r in read('energy-in'):E[r['mode'],r['route'],r['n'],r['OC'],r['growth']].append(r)
e=[]
for k,g in E.items():
 assert len(g)==int(k[2])
 for cap in (12,10.4):
  u,d=[max(float(r[i])for r in g)for i in ['upper_Ah','drive_Ah']]
  e.append([*k,cap,sum(float(r['h'])for r in g),u,d,cap-u,cap-d,int(max(u,d)<=cap)])
wr('energy','mode route starts assumed_V growth_W dispatch_each_Ah powered_h worst_upper_Ah worst_drive_Ah upper_margin_Ah drive_margin_Ah both_capacity_only',e)
print('critical',[(k,float(v['common_mm3']))for k,v in enumerate(read('interference'))if float(v['common_mm3'])>.0001])
