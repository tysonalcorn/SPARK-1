# SPDX-License-Identifier: MIT
"""Digital host and fixture ledgers. The four studies have different exclusions."""
import math,sys,csv
from pathlib import Path
G,E,S,L=map(Path,sys.argv[1:])
def table(d,n):
 with (d/(n+'.csv')).open()as f:return list(csv.DictReader(f))
def close(a,b):assert abs(a-b)<.000001,(a,b)
def key(rows,**k):
 v,=[r for r in rows if all(r[i]==j for i,j in k.items())]
 return v
s=table(S,'mass'); g=table(G,'mass'); e=table(E,'mass')
b=table(S,'breakdown')
assert sum(int(i['solids']) for i in b)==2475
feet=float(key(b,module='offboard')['kg'])
m=sum(float(i['kg'])for i in b)-feet
close(m,float(key(s,pose='park',mode='travel')['kg']))
for r in s:
 if r['mode']=='bench':close(float(r['kg'])-float(key(s,pose=r['pose'],mode='travel')['kg']),feet)
for r in g:
 if r['mode']=='work':close(float(r['kg'])-float(key(g,pose=r['pose'],mode='travel',cost=r['cost'])['kg']),feet)
for r in e:close(sum(float(r[i])for i in ('starting','repl','keeper','extra')),float(r['kg']))
for r in table(L,'continuity43'):
 assert int(r['initial'])-int(r['retired'])==int(r['retained_bounds'])==int(r['present'])-int(r['new'])
 assert int(r['retained_leds'])==56
print('detached study feet only kg',round(feet,6),'energy-ledger masses',len(e))
for h,w,record,cost in [('G63',245.5,key(g,pose='park',mode='travel',cost='base'),'travel:base'),('S61',217.5,key(s,pose='park',mode='travel'),'travel')]:
 def deficit(i):
  x,y=(float(i.get(k,i.get(k.upper())))for k in 'xy')
  return (x+11-187*y/w)/math.hypot(1,187/w)
 k=float(record['kg'])
 head=key(table(L,'platform43'),source=h+'-direct',mode=cost,pose='park')
 close(float(head['L42']),k)
 close(float(head['kg'])-k,.248591353)
 if h=='G63':
  close(float(record['RFdeficit_mm']),deficit(record))
  bus=key(e,host='G',case='rack',scope='bus',extra='4.5')
  close(float(bus['starting']),float(key(g,cost='bus',pose='park',mode='travel')['kg']))
  print('G63 EE65 separate kg with rack and growth',bus['kg'],'plus rejected L43 delta once',round(float(bus['kg'])+float(head['delta']),6))
 else:
  print('S61-C separate reach bus kg',key(s,mode='travel',pose='reach_bus')['kg'])
 print(h,'travel kg detached work feet omitted',round(k,6),'with direct L43',round(float(head['kg']),6),'RF deficit mm before / after',round(deficit(record),3),round(deficit(head),3))
 assert deficit(record)>36 and deficit(head)>36
a=table(S,'access');u=table(S,'early')
assert len(a)==len(u)==128 and set(x['id']for x in a)==set(x['id']for x in u)
assert not any(int(x['unresolved'])for x in u)
print('S61 early initial obstructed / 128',sum(int(x['early'])>0 for x in a),'after corrections 0, late blocked',sum(int(x['late'])>0 for x in a))
j=table(S,'bench')
for option,count in [('RFpatch',216),('RFboth',18),('feetLoss',0)]:
 rows=[x for x in j if x['fault']==option]
 assert len(rows)==216 and sum(int(x['feasible'])for x in rows)==count
 print('S61 stationary submitted equilibria',option,count,len(rows))
