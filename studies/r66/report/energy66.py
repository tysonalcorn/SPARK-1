# SPDX-License-Identifier: MIT
"""Independent summation, time-to-first-reserve, simultaneous voltage vs nominal energy,
and duty-window lower bound. Stationary dynamometer terms from EE65, no field data."""
import csv,math,sys
from pathlib import Path
P=Path(sys.argv[1])
def rows(stem):
 with open(P/(stem+'.csv')) as f:return list(csv.DictReader(f))
all_steps=rows('stages')
def steps(c,r):return [x for x in all_steps if x['case']==c and x['route']==r]
def Wh(a,w):return sum(float(x[w])*float(x['s']) for x in a)/3600
def safe(a,w,cap):
 elapsed=0
 for x in a:
  power=float(x[w]);dt=min(float(x['s']),max(0,cap)*3600/power)
  elapsed+=dt;cap-=power*dt/3600
 return elapsed/60
for i,r in enumerate(rows('energy')):
 a=steps(r['case'],r['route']);cap=float(r['cap'])
 assert a and abs(Wh(a,'upper')-float(r['U']))<2e-6 and abs(Wh(a,'traction')-float(r['D']))<2e-6
 t=min(safe(a,k,cap)for k in ('upper','traction'))
 assert abs(t-float(r['until_reserve']))<.00001
 if r['case'] in ('source','rack','smooth') and r['state']=='curve':
  print(r['case'],r['route'],'upper / drive Wh, first reserve min',*(round(Wh(a,k),2)for k in ('upper','traction')),round(t,2))
print(i+1,'energy traces reproduced')
cap=(1355.4-3.281*39.5)*.544
for case in ('rack','smooth'):
 a=steps(case,'mixed3')
 moving=sum(float(x['s'])for x in a if x['move']=='1')/60
 assert abs(moving-111)<1e-5
 loss=Wh(a,'traction')-cap
 print(case,'3h drive deficit Wh, mean W cut vs 666.84, maximum 3h average per pack W',round(loss,2),round(loss/3,2),round(cap/3,2))
 print('moving minutes, 18 full windows at 360s, min overrun min',moving,108,moving-108)
 # Non-overlapping intervals bound. A repeating 6+4 clock with 111 moving min needs 18 rest blocks before finishing.
 print('6+4 clock minimum span min',moving+math.floor((moving-1e-5)/6)*4)
 # Apply 19 A, 41.5 V sensitivity at 20% pack, nominal and worst path. High root of P=I*(Voc-IR).
 z=steps(case,'survey')
 for k,signal in (('upper','upper'),('traction','peakD')):
  v=max(z,key=lambda x:float(x[signal]))
  w=float(v[signal])
  print(case,k,'survey peak model',v['stage'],round(w,2))
  for i in rows('bus'):
   if (i['soc'],i['T'],i['limit'],i['path'],i['model'])!=('20','0','19','max','short'):continue
   oc,R=map(float,(i['ocv'],i['R']))
   V=(oc+math.sqrt(oc*oc-4*R*w))/2
   I=min(19,(oc-41.5)/R)
   assert abs(I*(oc-I*R)-float(i['W']))<.0001
   print('0C 20% max short',i['sec'],'s V, allowed W, reserve W',round(V,3),round(float(i['W']),2),round(float(i['W'])-w,2))
# All available chemical capacity does not give permission to exchange hardware.
for r in rows('schedule'):
 if r['case']=='rack' and r['state']in ('curve','cold'):
  rooms=list(map(int,r['room_count'].split('/')))
  assert sum(rooms)==24 and len(rooms)==int(r['n'])
  assert abs((len(rooms)-1)*1299.98-float(r['new_spares_USD']))<1e-6
  assert int(r['charging_credit'])==0
  print(r['state'],'staffed example rooms, sets, extra USD, at-risk min margin Wh',r['room_count'],len(rooms),r['new_spares_USD'],round(float(r['margin']),2))


# Impossible free-door control to separate energy from task availability.
a=steps('rack','survey')
exc=lambda x:x['stage'].startswith('door')or x['stage']=='extra contact'
q=[x for x in a if not exc(x)]
print('survey after removing even all door and extra-contact time, U / D Wh',round(Wh(q,'upper'),2),round(Wh(q,'traction'),2))
assert min(Wh(q,'upper'),Wh(q,'traction'))>cap
print('door path moving seconds already budgeted',sum(float(x['s'])for x in a if x['stage']=='door path'))
assert all(r['approved_orders']=='0'for r in rows('incremental'))
# Power that could actually be allocated to cruise at fixed restart and non-cruise loads.
for c in ('rack','smooth'):
 mixed=steps(c,'mixed3')
 phases=[r for r in mixed if r['stage'] in ('door path','retreat','interroom','moving scan')]
 dt=sum(float(r['s']) for r in phases)/3600
 assert abs(dt-1.6)<1e-8
 fixed=Wh(mixed,'traction')-Wh(phases,'mot')
 cruise=(cap-fixed)/dt
 assert all(float(x['mot'])>cruise for x in phases)
 print(c,'3h aggregate motor cruise W in trace / maximum for unchanged other loads',round(Wh(phases,'mot')/dt,2),round(cruise,2))
 restart=max(float(r['peakD'])for r in mixed if r['stage']=='restart')
 print(c,'restart W / excess at low-charge 30s envelope',round(restart,2),round(restart-445.44,2))

