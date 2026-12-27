# SPDX-License-Identifier: MIT
"""Geometric support screen and bed-loss cases, without drive or mass credit."""
from pathlib import Path
import math,sys,csv
P=Path(sys.argv[1])
def rows(n):
 with (P/(n+'.csv')).open()as f:return list(csv.DictReader(f))
def bounds(r):return list(map(float,r['bounds'].split()))
beds=[bounds(r)for r in rows('transfer_fixture')if r['id'].startswith('b')]
base=bounds(rows('transfer_group')[0])
def usable(dx,d):
 a=max(d[0],base[0]-dx);b=min(d[3],base[3]-dx)
 if b-a>=5:return (a,b)
def margin(dx,lost):
 s=[usable(dx,b)for i,b in enumerate(beds)if i!=lost]
 s=[t for t in s if t]
 if not s:return None
 return min(-33.5-dx-min(a for a,b in s),max(b for a,b in s)-6.5+dx)
for lost in [-1,0,1,2]:
 r=[i for i in rows('projection')if int(i['lost'])==lost]
 assert len(r)==501
 failed=[];none=0
 for a in r:
  i=int(a['travel']);t=margin(i,lost)
  if t is None:none+=1
  else:assert abs(t-float(a['min_margin_mm']))<1e-6
  if t is None or t<0:failed.append(i)
  assert bool(int(a['ok']))==(t is not None and t>=0)
 print('lost',lost,'no support',none,'fails',len(failed),'first',min(failed,default='-'))
# Last contact on b2 ends at travel 86 and b1 ends at 171. b0 face must be duplicated.
for h in ['K','G']:
 w=[r for r in rows('platen')if r['stage'].startswith('withdraw_')and r['host']==h]
 assert len(w)==12
 for row in w:
  _,deg,pad=row['stage'].split('_')
  t=math.radians(float(deg));pad=float(pad);l=154.5*math.sin(t)+46.5*math.cos(t)
  assert abs(108.5-l-pad-bounds(row)[2])<.00001
 print(h,'withdrawal envelope collisions in',sum(int(r['hits'])>0 for r in w),'of',len(w),'studies')
print('The envelope test omits bed contact. Worst box bottom after 5 mm raise, 1 deg pitch and 2 mm down = 57.311 mm vs raised beds at 62.')
print('If the platen loses its rear member, a separate full-travel retention path must carry both sides of the CG range. No restraint rating established.')
