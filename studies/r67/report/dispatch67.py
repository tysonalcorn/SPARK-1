# SPDX-License-Identifier: MIT
"""Enumerate allowed 24-room partitions for precharged pairs. No motion or charger commands."""
from pathlib import Path
from itertools import combinations
from collections import Counter
import csv,sys
D=Path(sys.argv[1])
def read(name):
 with (D/(name+'.csv')).open()as f:return list(csv.DictReader(f))
cap=(1355.4-3.281*39.5)*.544
for key in ('pair','shift','guard'):
 stages=[r for r in read('stages') if (r['key'],r['mode'],r['route'])==(key,'plan','survey')]
 assert [int(r['idx'])for r in stages]==list(range(30))
 blocks={}
 for first in range(1,25):
  for last in range(first,25):
   w=Counter((0,1,2,29))
   for i in [*range(3,13),19,20,22,23,24,25]:w[i]=(last-first+1)/24
   if first>1:
    w[3]+=2/24;w[12]+=2/24;w[20]+=2/55.5
   if last==24:w.update((26,0,27,28,29))
   else:w[3]+=2/24
   for i in range(13,19):w[i]=((first>8)+(last>8)+(last-1)//8-(first-1)//8)/3
   # Add 30-minute hold and 2 Wh reserve per outing. Count 30 min once in clock.
   sec=sum(float(stages[i]['s'])*v for i,v in w.items())
   w[21]=1
   def watts(rail):
    return 2+sum(float(stages[i]['s'])*float(stages[i][rail])*v/3600 for i,v in w.items())
   blocks[first-1,last]=sec/60,watts('U'),watts('D')
 for mult in (1.,1.05):
  best=None
  for n in range(1,8):
   for cuts in combinations(range(1,24),n-1):
    ids=(0,*cuts,24)
    legs=[blocks[x,y]for x,y in zip(ids,ids[1:])]
    peak=max(max(u,d)for t,u,d in legs)*mult
    if peak>cap:continue
    duration=sum(a[0]for a in legs)+25*(n-1)+30
    ans=(peak,duration,ids)
    if best is None or ans<best:best=ans
   if best:break
  p,t,leg=best
  r=next(a for a in read('dispatch')if a['key']==key and a['mode']=='plan' and a['state']=='cruise' and float(a['load'])==mult and int(a['sets'])==n and int(a['delay'])==420)
  assert abs(float(r['minutes'])-t)<1e-5 and abs(float(r['min_Wh'])-cap+p)<1e-5
  print('%s %.2fx staffed %d pairs, rooms %s, min margin %.3f Wh, %.2f min, extra pairs $%.2f excluding supports'%(key,mult,n,'/'.join(str(b-a)for a,b in zip(leg,leg[1:])),cap-p,t,(n-1)*1299.98))

