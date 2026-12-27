# SPDX-License-Identifier: MIT
"""Fresh comparison across distinct assemblies. No manufacturing coordinates for production."""
import csv,sys,math,itertools,contextlib,io
from pathlib import Path
S,E,L=map(Path,sys.argv[1:])
def rows(d,k):
 with (d/(k+'.csv')).open()as f:return list(csv.DictReader(f))
def ext(t):return tuple(float(t[c])for c in 'xyzXYZ')
def overlap(a,b):
 return math.prod(max(0,min(a[i+3],b[i+3])-max(a[i],b[i]))for i in range(3))
fixture={t['id']:tuple(map(float,t['bounds'].split()))for t in rows(E,'transfer_fixture')}
centers=sorted(set((q[0]+q[3])/2 for k,q in fixture.items()if k.startswith('well')))
for code in ('U','B'):
 host={q['id']:ext(q) for q in rows(S,'S60-'+code+'-lower_index')}
 rail=[host['railP'+str(i)]for i in range(2)]
 clashes=[overlap(fixture['b1'],q) for q in rail]
 print(code,'full lower body count',len(host),'b1 against P0/P1 box test mm3',*clashes)
 assert sum(clashes)==(78400 if code=='B'else 0)
 offsets=[(a[0]+a[3])/2-c for a,c in zip(rail,centers)]
 print('tool corrections mm',*offsets)
 # Alternative separate bed bands. Use actual .step/BREP receipt for contact identity.
 rear,front=rail[0][0]-4,rail[1][3]+4
 for tol in [0,2]:
  # Need 5 mm contact length. Resultants stay at least 2 mm inboard.
  # Front pad last touches at dx=141-front-tolerance-5. Immediately after,
  # only rear pad remains. Rightmost CG with uncertainty 24 mm is 10.5-dx.
  work=141-front-tol-5
  limit=rear-tol-2-10.5+work
  # sample 0 through full stroke in 0.1 mm steps. Include onset of rear-only support.
  mx=[]
  for i in range(5001):
   t=i/10
   pads=[(max(a,-168-t),min(b,141-t))for a,b in [(-765,rear-tol),(front+tol,126)]]
   use=[(a+2,b-2)for a,b in pads if b-a>=5]
   low=min(a for a,b in use);hi=max(b for a,b in use)
   mx.append(min(-13.5-t-24-low,hi-(-13.5-t+24)))
  assert abs(min(mx)-limit-.1)<1e-6
  print('rear/fore edges',rear,front,'independent edge error',tol,'worst forward margin just after',work,'mm =',limit,'mm')
 print('Y reaction-center margins inner / outer with +/-24 mm CG and 2 mm error',31-24-2,48-24-2)
print('Ideal level contact and rigid bank only. Each surviving bank needs its own coupled fore and aft left/right supports and load-rated frame.')
for fn,k in [('access','early_count'),('access','late_count'),('tools','hits'),('extraction','conflicts'),('misalign','hits'),('slide','conflicts'),('bolts_in','mm3')]:
 t=rows(S,fn)
 print('S60',fn,k,sum(float(q[k])>1e-5 for q in t),'blocked of',len(t))
for n in range(5):
 t=[r for r in rows(S,'partial')if int(r['n'])==n and r['case']=='sizing']
 print(n,'reserved supports, best of',len(t),'layouts',max(int(r['equilibrium_of_324'])for r in t),'of 324')
for t in rows(L,'continuity42'):
 assert int(t['initial'])-int(t['retired'])==int(t['retained_bounds'])
 assert int(t['new'])+int(t['retained_bounds'])==int(t['present'])
 print(t['host'],'before/after',t['initial'],t['present'],'retained LED count',t['retained_leds'])
for host in ('core','option'):
 trial=[q for q in rows(S,'force') if q['architecture']==host and q['RF_zero']=='1']
 assert len(trial)==864 and sum(int(q['peak'])for q in trial)==0
 print(host,'zero RF torque peak paired solutions',0,'of',len(trial))
# Rerun support geometry after the parked support change. Do not copy L42 resultants.
with contextlib.redirect_stdout(io.StringIO()):
 from stop65 import ground,vertical,case
for row in rows(L,'wheel_summary42'):
 if row['stage']!='L42':continue
 h=row['host'];posture=row['pose'];gap=int(row['gap'])
 t,=[r for r in rows(L,'platform42')if r['source']==h and r['pose']==posture]
 m,x,y,z=[float(t[k])for k in ('kg','x','y','z')]
 p,g=ground('option'if gap else 'core',gap)
 force=m*9.80665
 out=[vertical(p,g[q],force,x+dx,y+dy,z,a,b)for q,dx,dy,a,b in case];found=[v for v in out if v]
 assert int(row['solutions'])==len(found)
 value=max(v[0]+v[2]*force/2 for v in found)
 assert abs(value-float(row['E2']))<1e-4
 print('L42 on',h,posture,'kg',round(m,3),'of 324',len(found),'2 mm work proxy N',round(value,1))
