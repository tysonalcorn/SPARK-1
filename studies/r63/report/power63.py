# SPDX-License-Identifier: MIT
"""EE61 upper service load and attended resupply. No hardware control."""
from pathlib import Path
import sys,csv,math,collections
t=Path(sys.argv[1])
def read(n):return list(csv.DictReader((t/(n+'.csv')).open()))
def iseq(a,b):assert math.isclose(a,float(b),rel_tol=1e-7,abs_tol=1e-5),(a,b)
ph=collections.defaultdict(list)
for r in read('phase'):
 e=sum(float(r[k])for k in list(r)[7:-1])
 iseq(e,r['total_W']);s=float(r['seconds'])
 iseq(s*e/3600,r['Wh'])
 ph[r['case'],r['route']].append((s/60,s*e/3600))
assert len(ph)==33
for r in read('summary'):
 rows=ph[r['case'],r['route']]
 iseq(sum(x[1]for x in rows),r['Wh']);iseq(sum(x[0]for x in rows)/60,r['hours'])
print('EE61 upper. All',sum(map(len,ph.values())),'phases summed, all 33 Wh and time aggregates matched.')
base=1440;ref=1355.4;g=.8*.85*.80
print('U30 dispatch multiplier',round(g,4),'nominal %.2f example %.2f Wh at assumed factors. Example 37 V terminus, no qualification.'%(base*g,ref*g))
def endurance(rows,remaining):
 elapsed=0
 for dt,e in rows:
  if remaining<e:return elapsed+remaining*dt/e
  remaining-=e;elapsed+=dt
 return elapsed
for c in ['full','meter']:
 for rt in ['mixed3','mixed4','survey']:
  z=ph[c,rt];e=sum(y for x,y in z);h=sum(x for x,y in z)/60
  print('%s %s %.2f Wh, min fresh %.2f Wh, slack name/example %+.2f/%+.2f Wh (%+.2f/%+.2f W), reserve or end %.2f/%.2f min'%(c,rt,e,e/g,base*g-e,ref*g-e,(base*g-e)/h,(ref*g-e)/h,endurance(z,base*g),endurance(z,ref*g)))
def partition(data,max_wh,holds):
 # Reallocate the 24 equal room units into legs. Define time and energy in parallel.
 solution=[(0.,0,(),0.,max_wh)]+[None]*24
 for j in range(1,25):
  feasible=[]
  for p in range(j):
   if solution[p] is None:continue
   k=j-p
   w=[0.]*30
   for index in (0,1,2,29):w[index]=1
   for index in (*range(3,13),19,20,22,23,24,25):w[index]=k/24
   for index in range(13,19):
    w[index]=((p>=8)+(j>8)+(p<8<j)+(p<16<j))/3
   if p:
    w[3]+=1/12;w[12]+=1/12;w[20]+=2/55.5
   if j<24:w[3]+=1/12
   else:
    for index in (0,26,27,28,29):w[index]+=1
   dt,leg=[sum(f*x[d]for f,x in zip(w,data,strict=True))for d in (0,1)]
   m=max_wh-leg-2-holds*data[21][1]
   if m<0:continue
   time,n,cuts,e,margin=solution[p]
   feasible.append((time+dt+20*(p>0),n+1,cuts+(k,),e+leg,min(m,margin)))
  solution[j]=min(feasible,default=None)
 if solution[24] is None:return None
 dt,n,cuts,e,margin=solution[24]
 return dt+holds*data[21][0],n,cuts,e+holds*data[21][1],margin
s=read('schedule')
print('Sequential shortest upper legs. A single delay assigned to the worst leg for capacity, once in elapsed time. No traction service.')
for c in ['full','meter']:
 for cap in [base,ref]:
  for waits in [1,2]:
   a=partition(ph[c,'survey'],cap*g,waits)
   if not a:print('no room partition',c,cap,waits);continue
   dt,n,cuts,e,m=a
   if cap==base:
    r,=[z for z in s if (z['case'],z['state'],z['pack'],z['second_wait'])==(c,'aged0','U30',str(waits-1))]
    iseq(dt,r['elapsed']);iseq(n,r['n']);iseq(e,r['upper_Wh'])
   print(c,cap,waits*30,'min wait. %d packs, %.1f min, %.1f Wh, %.1f Wh least slack, $%.2f pack references'%(n,dt,e,m,n*649.99))
p=651.24738294
v=(44+math.sqrt(44**2-4*.35*p))/2
print('44 V source R=0.35 ohm, P=%.2f W -> %.3f V %.3f A. At 40.5 V guard max %.2f W, R<=%.4f ohm'%(p,v,p/v,40.5*(44-40.5)/.35,40.5*(44-40.5)/p))
r=read('reg');print('EE61 regulated 5 V budget: %.2f A peak and %.1f C proxy at 40 C ambient'%(max(float(z['body_A_5V'])for z in r),max(float(z['body_T_case40_C'])for z in r)))
print('TEP5 cost reduction screen $%.2f, nominal box factor %.2f, extra mass estimate %.3f kg before mounts.'%(297.27-97.89,161*36*68/(85*40.5*61),.563-.287))

