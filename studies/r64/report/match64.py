# SPDX-License-Identifier: MIT
from pathlib import Path
from math import sqrt,pi,cos,sin,hypot
from collections import Counter,defaultdict
import csv,sys
def read(p,n):
 with (p/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def eq(a,b,tol=1e-5):assert abs(float(a)-float(b))<tol,(a,b)
from decimal import Decimal as D
s,e,g,l=map(Path,sys.argv[1:])
table={i['case']:i for i in read(s,'totals')}
for key in ('park','reach'):
 a=next(r for r in read(g,'mass')if r['case']=='S58R' and r['pose']==key)
 totals={k:float(a[k])+sum(float(r[k])for r in read(s,'signed'))for k in ('kg','mx','my','mz')}
 q=table[key]
 eq(totals['kg'],q['kg'])
 for i in 'xyz':eq(totals['m'+i]/totals['kg'],q[i])
 print('S59 G61 S58R common origin mass kg',key,round(totals['kg'],5))
eq(float(table['sizing']['kg']),float(table['reach']['kg'])+4.6105071+7)
print('Registered paths / fit witnesses / hits',len(read(s,'register')),len(read(s,'fit')),sum(int(r['hits'])for r in read(s,'register')),sum(float(r['mm3'])>1e-4 for r in read(s,'fit')))
for row in read(s,'exchange'):
 print('Recorded readback',row['name'],row['valid'],round(float(row['STEP_mm3'])-float(row['native_mm3']),4))
for q in read(g,'S59_tie'):
 x=float(q['M6'])-float(q['tube'])-6.35-6-float(q['washer'])
 eq(x,q['nut_excess'])
for t in (65,70):
 values=[float(r['nut_excess']) for r in read(g,'S59_tie')if int(r['M6'])==t]
 print(t,'min and max screw length beyond nut mm',min(values),max(values))
for r in read(e,'Kforce'):
 vals=[t for t in read(s,'force')if all(t[k]==r[k]for k in ('case','RF_zero','flat'))]
 eq(len(vals),r['n']);eq(sum(int(t['peak'])for t in vals),r['intermittent'])
 eq(sum(int(t['S3'])for t in vals),r['rated'])
for row in read(e,'Kbudget'):
 volt,resistance,q,stations=[float(row[i])for i in ('Voc','R','logic_brake_each','corners')]
 current=min(20,(volt-40.5)/resistance)
 shaft=current*(volt-current*resistance)-27.192-(72.16+4*q)/.82
 eq(shaft,row['remaining_motor_W'])
 if volt==44 and resistance==.2 and stations==4:
  print('K 44V 200 milliohm logic per wheel, residual W, share of 4x379 at rated speed even lossless',q,round(shaft,3),round(shaft/(stations*379),4))
# Pricing sensitivities. Exclude shared bus, experimental mid rollers, validation and shipping for both.
res=read(Path(__file__).parent,'residual64')
A={r['id']:r for r in read(s,'one_corner') if r['scope']=='corner'}
bolts=25*D('.2516')
eq(bolts,6.29)
print('One accessory test offer 25 bolts for 16 installed, surplus',25-4*4)
for mode,rate,hours,addons in [('low',70,1,55),('planning',90,1.75,110),('high',120,2.5,220)]:
 def amount(key):
  x=[D(A[key]['scope_USD_'+k])for k in ('low','high')]
  return dict(low=x[0],high=x[1],planning=sum(x)/2)[mode]
 def cost(keys):
  return sum(D(r[mode])for r in res if r['line'] in keys.split())
 # Two-pin fit, clips, upper washers and eight two-head yokes. Placeholder, reference upper hardware excluded.
 shared=cost('FI')+D(A['A']['each_low_USD'])+bolts
 add=cost('BR RP SR EL IS')+addons
 bench=D(str(hours)) * rate
 labor_extra=dict(low=1.25,planning=2.375,high=3.5)[mode]
 other=amount('F')+amount('N')+amount('F1')+add+bench+D(str(labor_extra))*rate
 core=other+amount('K')
 print(mode,'K proxy, local extra material, total labor, setup with blank/min bolts, first and four USD',
       *(f'{j:.2f}' for j in (amount('K'),add,bench+D(str(labor_extra))*rate,shared,core+shared,4*core+shared)))
 if mode=='planning':
  # Derive a USD break-even point before EUR tires and before common bus.
  H=read(g,'corner_cost')
  base=sum(D(r['allocated'])for r in H if (r['kind']=='reference'and r['currency']=='USD')or r['line'] in ('A6','MR','MK'))
  stack=base+cost('BR SE RP AR SR EL IS')+sum(D(i[k])for i in read(g,'workshop')for k in ('low_hours','high_hours'))/2*90
  four=4*stack+cost('FI')
  print('K USD break-even per assembly before EUR wheel and common electrical costs',round((four-shared)/4-other,2))
  print('USD difference K vs HG before EUR and common supply',round(4*core+shared-four,2))
# Net changes do not add the whole L40 support assembly onto K39.
for i in read(l,'mass40'):
 if i['version']=='solid'and i['pose']=='park'and i['case']in ('catch','reserve','nocredit'):
  base=next(float(j['kg'])for j in read(g,'mass')if j['case']==i['case']and j['pose']==i['pose'])
  eq(float(i['net'])+base,i['kg'])
  print('G61 + L40 only',i['case'],round(float(i['kg']),3))

# Independent plane support replay. We compute linear triangle weights directly, without reading per-case loss outputs.
from itertools import product,combinations
names=['LF','RF','LB','RB','AL','AR']
xy=[(176,243),(176,-243),(-198,243),(-198,-243),(5,218.5),(5,-218.5)]
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def planes(rem):
 for ids in combinations(rem,3):
  p,q,r=[xy[i]for i in ids];det=cross(p,q,r)
  if abs(det)<1e-4:continue
  def w(t):return (cross(t,q,r)/det,cross(p,t,r)/det,cross(p,q,t)/det)
  def height(t):return sum(a*2*(i>3)for i,a in zip(ids,w(t)))
  if any(height(xy[i])>2*(i>3)+1e-7 for i in rem):continue
  yield ids,w,height((1,0))-height((0,0)),height((0,1))-height((0,0))
fails=0;failed=[];mobile={}
q=table['reach']
m,x,y,z=map(float,(q['kg'],q['x'],q['y'],q['z']))
for lost,dx,dy,ax,ay in product(range(4),(-24,0,24),(-24,0,24),(-.1,0,.1),(-.1,0,.1)):
 ok=[]
 for ids,w,sx,sy in planes([i for i in range(6)if i!=lost]):
  loads=w((x+dx+z*(ax+sx),y+dy+z*(ay+sy)))
  if min(loads)>=-1e-7:ok.append(dict(zip(ids,loads)))
 if not ok:fails+=1;failed.append(names[lost])
 if ax and not ay:mobile[names[lost],dx,dy,ax]=ok
print('Reach independent 2 mm failures /324',fails,dict(Counter(failed)))
assert fails==9
for mu in (.6,.25,.08):
 a=[i for i in read(s,'coupled')if i['case']=='reach'and float(i['muR'])==mu]
 n=0
 for r in a:
  dx,dy,ax=[float(r[t])for t in ('dx','dy','ax')]
  ps=mobile[r['loss'],dx,dy,ax]
  eq(bool(ps),r['static'])
  def check(v):
   fr=.15*m*9.80665
   for k,share,f in ((0,(243+y+dy)/486,.6),(1,(243-y-dy)/486,mu)):
    cap=sum(min(19/.075,m*9.80665*f*v.get(j,0))for j in (k,k+2))
    if cap+1e-6<share*fr:return False
   return True
  yes=any(check(v)for v in ps);eq(yes,r['rigid_brake']);n+=yes
 print('Rigid, supplied optimized upper, n at right grip',mu,n,sum(int(t['active_ideal'])for t in a),len(a))
# Exact S59 print planning records, not a fresh slice.
p=s.parent/'print'
T=read(p,'parts');B=read(p,'batch');C={i['option']:i for i in read(p,'choices')}
for k in ('same','mixed'):
 b=[i for i in B if i['batch']in C[k]['runs'].split()]
  # separate caps do not need tower allocation
 a=[i for i in T if i['CAD_id']in C[k]['runs'].split()]
 eq(sum(float(i['grams'])for i in a+b),C[k]['grams'])
 eq(sum(int(i['transitions'])for i in b),C[k]['tool_changes'])
 print('26 printable planning records change subset to',k,len(T)-6+int(C[k]['starts']),round(sum(float(i['grams'])for i in T)+float(C[k]['grams'])-float(C['six']['grams']),3),sum(int(i['seconds'])for i in T)+int(C[k]['seconds'])-int(C['six']['seconds']),'g and s')

