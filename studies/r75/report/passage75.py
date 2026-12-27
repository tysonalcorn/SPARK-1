# SPDX-License-Identifier: MIT
"""G74 mounted wheel subset on G75 carrier path. No supports or full host."""
import csv,sys
from pathlib import Path
from collections import Counter
from math import pi,sqrt
import cadquery as c
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
G,O=map(Path,sys.argv[1:])
def read(path):
 with path.open() as f:return list(csv.DictReader(f))
def overlap(a,b):
 op=BRepAlgoAPI_Common(a.wrapped,b.wrapped)
 assert op.IsDone()
 return sum(x.Volume() for x in c.Shape.cast(op.Shape()).Solids())
def bounds(p):
 a=p.BoundingBox()
 return a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax
def check(p,r):
 assert p.isValid() and abs(p.Volume()-float(r['mm3']))<.001,r['id']
 assert max(abs(a-b)for a,b in zip(bounds(p),map(float,r['extents'].split())))<.001,r['id']
def across(b,t,d):return all(min(b[i+3]+d[i],t[i+3])-max(b[i]+d[i],t[i])>1e-6 for i in range(3))
src=read(G/'installed.csv')
shapes=c.Shape.importBrep(str(G/'installed.brep')).Solids()
assert len(shapes)==len(src)==374
body={}
for p,r in zip(shapes,src):
 check(p,r);body[r['id']]=p
foot={k:bounds(p)for k,p in body.items()}
# Analytic disconnected leads. Quarter-turn arcs starting horizontally,
# hanging ends, 200 mm centerline, rectangular plug allowances.
leads={}
for name,y,R,w,b,h in [('power',-163.5,55,5,26,22),('signal',-138.5,60,6,36,22)]:
 x=89;z=36.5
 end=z-R-(200-(160-x-R)-R*pi/2)
 points=[(160,y,z),(x+R,y,z),(x+R-R/sqrt(2),y,z-R+R/sqrt(2)),(x,y,z-R),(x,y,end)]
 a,t,m,e,d=points
 arc=c.Wire.assembleEdges([c.Edge.makeLine(a,t),c.Edge.makeThreePointArc(t,m,e),c.Edge.makeLine(e,d)])
 leads[name]=c.Solid.sweep(c.Wire.makeCircle(w,a,(-1,0,0)),[],arc,True,True)
 leads[name+'Plug']=c.Solid.makeBox(b,h,40,(x-b/2,y-h/2,end-40))
 assert abs(arc.Length()-200)<1e-5 and abs(leads[name].Volume()-pi*w*w*200)<.00001
for r in read(O/'plug_offset.csv'):
 off=float(r['each_offset'])
 v=overlap(leads['powerPlug'].translate((0,off,0)),leads['signalPlug'].translate((0,-off,0)))
 assert abs(v-float(r['plug_overlap_mm3']))<1e-4
 assert abs(float(r['between_plugs'])-3+2*off)<1e-8
print('Two rectangular plug gauges meet at 1.5 mm opposing error and overlap %.3f mm3 at 2 mm.'%v)
covers=read(O/'cover_sets.csv')
paths=read(O/'vehicle_path.csv')
pairs=Counter()
for station in ('LF','RF','LB','RB'):
 sign=1 if station[0]=='L' else -1
 roll={k:body[station+'_'+k]for k in ('housing','wheel','pin0','pin1')}
 for k,p in leads.items():
  if station[1]=='B':p=p.mirror('YZ').translate((-22,0,0))
  if sign>0:p=p.mirror('XZ')
  roll[k]=p
 prefix=station+'_'
 excluded={r['id'] for r in covers if r['corner']==station}
 # Retain six through-bolts, undo module screws and outer keeper in the comparison.
 fixed={k:v for k,v in body.items()if k not in excluded and not k.startswith(tuple(prefix+m for m in ('wheel','pin','housing','tie','jam','flatplate','roof','shield','flange')))}
 step=[r for r in paths if r['station']==station]
 assert len(step)==98 and sum(k.startswith(prefix+('up' if 'up' in k else 'tie')) for k in fixed)==6
 events={k:bounds(p)for k,p in roll.items()}
 bottom=1e6;checked=0;start=sum(pairs.values())
 for r in step:
  d=tuple(float(r[k])for k in ('dx','dy','dz'))
  count=0
  for k,f in events.items():
   bottom=min(bottom,f[2]+d[2])
   for key,t in fixed.items():
    if not across(f,foot[key],d):continue
    count+=1;pairs[k]+=1
    vol=overlap(roll[k].translate(d),t)
    assert vol<1e-5,(k,key,d,vol)
  assert count==int(r['pairs']) and int(r['hits'])==0
  checked+=count
 assert checked==sum(pairs.values())-start==76
 assert abs(bottom+240.2522204)<1e-4
 angle=body[prefix+'joined']
 # A premature 1 mm vertical displacement before the two pilot ends have withdrawn.
 def early(travel):
  return sum(overlap(roll[k].translate((0,sign*travel,-1)),angle)for k in ('pin0','pin1'))
 v1,v2=early(4.4),early(4.5)
 assert v1>0 and v2<1e-5,(v1,v2)
 print('%s 98 poses, 76 Boolean pairs clear, low Z %.3f. At 4.4 mm then 1 mm down, two pilots overlap %.4f mm3.'%(station,bottom,v1))
assert len(paths)==392 and pairs==Counter(housing=104,power=72,signal=72,pin0=28,pin1=28)
print('304 positive box pairs. No external support, plug ratings, human reach, restraint, continuous path or release.')
