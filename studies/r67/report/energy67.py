# SPDX-License-Identifier: MIT
"""Offline two-domain energy integration. Power traces are assumptions. No live control."""
import csv, sys, math
from pathlib import Path
from collections import defaultdict
E,G=map(Path,sys.argv[1:])
def data(d,n):
 with (d/(n+'.csv')).open()as f:return list(csv.DictReader(f))
def close(x,y,t=2e-5):assert abs(float(x)-float(y))<t,(x,y)
net=1355.4-(29.281-26)*39.5
capacity=net*.544
caps={'cruise':capacity,'cold':net*.416,'age70':net*.476,'room':net*.64}
trace=defaultdict(list)
for r in data(E,'stages'):
 if r['key'] in ['pair','guard','shift']:
  trace[r['key'],r['mode'],r['route']].append(r)
def energy(steps,cap,extra=0):
 U=D=minutes=0
 for r in steps:
  u,d,t=map(float,(r['U'],r['D'],r['s']))
  d+=float(r['move'])*extra
  minutes+=max(0,min(t,(cap-U)*3600/u,(cap-D)*3600/d))/60
  U+=u*t/3600;D+=d*t/3600
 return U,D,minutes
n=0
for r in data(E,'energy'):
 k=r['key'],r['mode'],r['route']
 if k not in trace:continue
 U,D,m=energy(trace[k],caps[r['state']])
 for name,v in [('U',U),('D',D),('reached',m)]:close(r[name],v)
 assert int(r['energy_only'])==int(max(U,D)<=caps[r['state']]);n+=1
assert n==216
print('Reintegrated',n,'mixed/survey traces and energy-only reserve times')
print('Each rail plan %.3f Wh, cold %.3f Wh. T4 conditional no new mass or pickup energy.'%(capacity,caps['cold']))
p=next(r for r in data(G,'power')if r['case']=='T4'and r['pack']=='guard'and r['route']=='mixed3')
close(p['release_pulse_W'],42.6*4);close(p['free_run_W'],4*4.7)
for key in ('pair','shift','guard'):
 for route in ('mixed3','mixed4','survey'):
  a=trace[key,'plan',route];moving=sum(float(r['s'])*int(r['move'])for r in a)/60
  U,D,m=energy(a,capacity);up,dp,tm=energy(a,capacity,4*4.7/.89)
  close(dp-D,4*4.7/.89*moving/60)
  if route=='mixed3':
   close(moving,111)
   half=energy(a,capacity,9.4/.89)
   print('  Two extra coils add %.2f Wh. D margin %+.2f Wh, first reserve %.2f min'%(half[1]-D,capacity-half[1],half[2]))
   # Allow perfect redistribution, even credit 100% conversion and remove incremental shift loss on 18 W.
   # This is an arithmetic sensitivity, without replacement of any named protective hardware.
   q=18*3*(1/.84-1/.89)if key=='guard'else 0
   ideal=2*capacity-U-D-moving*18.8/60+q
   print('%s: ideal two-rail headroom incl lossless extra coils, credit for transfer loss %.2f Wh'%(key,ideal))
   assert ideal<0
  print('%s %s U/D %.2f/%.2f Wh, reserve %.2f min. Moving %.2f min. T4 +%.2f Wh, D margin %.2f Wh, reach %.2f min'%(
       key,route,U,D,m,moving,dp-D,capacity-dp,tm))
  assert dp>capacity
rows=[r for r in data(E,'sag') if (r['case'],r['domain'],r['wire'],r['T'],r['soc'],r['s'])==('guard','D','short','0','20','30')]
assert len(rows)==7
for r in rows:
 if r['stage'] not in ('restart','car sill'):continue
 V0,R,P=map(float,(r['OCV'],r['R'],r['need']))
 Vmin=41.5;pmax=Vmin*min(19,(V0-Vmin)/R);close(pmax,r['limit'])
 V=(V0+math.sqrt(V0*V0-4*R*P))/2
 close(V,r['Vpred']);assert P>pmax
 print('Guard %s 0 C 20%% proxy %.2f/%.2f W; load-line %.3f V %.2f A, max R at 41.5V %.1f mOhm'%(
 r['stage'],P,pmax,V,P/V,1000*Vmin*(V0-Vmin)/P))
print('Guard D margin alone buys %.1f minutes of additional four-coil travel.'%((capacity-energy(trace['guard','plan','mixed3'],capacity)[1])*.89*60/18.8))

