# SPDX-License-Identifier: MIT
"""Transfer sampling, journal witnesses and inverse brake requirement.
No fixture, controller or safety performance implied."""
from pathlib import Path
from math import pi,radians,degrees,isclose
from collections import defaultdict
import csv,sys
def read(name):
 with (Path(sys.argv[1])/(name+'51.csv')).open()as f:return list(csv.DictReader(f))
def same(a,b):
 assert isclose(a,b,abs_tol=1e-7),(a,b)
states=defaultdict(list)
fork=defaultdict(list)
for row in read('landingfit'):
 if row['stage']=='shift':
  assert int(row['hits'])==0 and float(row['mm3'])==0
  states[float(row['y']),float(row['down'])].append(row['part'])
 if row['part'].startswith('fork') and row['part'].endswith('head'):
  fork[row['stage']].append(int(row['hits'])>0)
parts=set(states[0,0])
assert len(parts)==57 and len(states)==24
assert all(set(v)==parts and len(v)==57 for v in states.values())
assert list(states)==sorted(states) and all(y==0 or z==145 for y,z in states)
assert max(states)==(348,145)
for k,v in [('before plate',0),('hex shaft',4),('short driver',4)]:
 assert len(fork[k])==4 and sum(fork[k])==v
print('57 parts x 24 poses = 1368 sampled records. Four fork paths clear early, both late sets blocked.')
for i,s in enumerate(['Y','down']):
 values=sorted(set(x[i]for x in states))
 print(s,'maximum unsampled step',max(b-a for a,b in zip(values,values[1:])),'mm')
a=read('joint')
pairs=set()
for r in a:
 if r['series']=='bushing' and r['translation']=='0.01 0 0':
  same(float(r['overlap']),0.119999778)
  pairs.add((r['part'],r['other']))
assert len(pairs)==4
print('All four journal samples at +0.01 mm X report 0.1200 mm3 interference.')
t={}
b=read('inverse')
assert len(b)==216
for row in b:
 J,n,m,d,dt=map(float,(row[k]for k in ['J','rpm','external','drive','latency_ms']))
 w=n*pi/30; F=m+d; sec=dt*.001
 used=w*sec+F*sec**2/(2*J)
 same(degrees(used),float(row['free_deg']))
 remaining=radians(9)-used
 assert int(row['feasible'])==int(remaining>0)
 if remaining>0:
  # Kinetic energy at engagement plus external/drive work up to the limit.
  torque=(0.5*J*w**2+F*radians(9))/remaining
  same(torque,float(row['ideal_minimum_installed_Nm']))
 else:
  assert row['ideal_minimum_installed_Nm']==''
  torque=None
 if (J,n,m,d)==(.037506465,1.204,4.95,0):
  t[dt]=torque
print('216 latency rows verified using work and energy. 4.95 Nm case, 1.204 rpm, no drive, J=0.037506465.')
for dt in sorted(t):
 print(int(dt),'ms',('%.4f Nm'%t[dt]) if t[dt] else 'already beyond 9 deg')
print('9 deg remaining budget at fault onset. Installed step torque is a requirement only.')
