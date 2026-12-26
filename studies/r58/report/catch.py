"""Matched small-angle static contact loss on 2% descent. No actuation.
Runs with ledger.py and the same arguments. A free joint cannot be assumed locked."""
import contextlib,io
from math import hypot,degrees
with contextlib.redirect_stdout(io.StringIO()):
 from ledger import *
# Check amounts on the actual moving structures. The wheel drive allowances remain 5 kg each.
mov=rows(g,'moving')
mw=fsum(float(i['kg'])for i in mov)
my=fsum(float(i['kg'])*float(i['y'])for i in mov)/mw
left=one(rows(s,'mass'),pose='park_test',unit=5.,case='placed',extra=0)
m0,rx,ry,rz=(float(left[k])for k in ('rocking','rx','ry','rz'))
ms,mx,_,mz=cg(total([vec(dict(kg=m0,x=rx,y=ry,z=rz)),adjust]))
emit('rear moving kg and Y mm',mw,my,'side moving kg and X,Z mm',ms,mx,mz)
# S52-Q inherited tire station centers in mm. Unbraked nose, heel and arm bridge
# remain in contact after both negative-Y main contacts lose the ground.
# z-down clearance plane h = a + b*x + c*y. Pitch and roll are small.
b=(1.5-3.5)/(182+206)
c=(5-1.5-b*(58-182))/(-198+5)
def fall(x,y):return 1.5+b*(x-182)+c*(y+5)
assert fall(58,198)<5
grade=.02
gn=9.80665/hypot(1,grade)
for name in ('S53+SKF','G55+K55'):
 side=name=='S53+SKF'
 # EE55, 0.5 kg included, neither extra nor adverse allowance on either architecture.
 m,x,y,z=cg(total([placed,skin,sides[name]]))
 N=m*gn
 # One surviving drive contact. Other wheel and travel stop both stay clear.
 X,arm=(176,221) if side else (-202,270)
 theta=-fall(X,236)/arm
 if side:
  other=-fall(-202,236)+157*theta
  limit=1.1
  # x=N-beam weight arm plus its projection from local tilt and grade.
  # Grant all required uphill force at LF. This increases its normal reaction.
  mom=gn*ms*((mx+45)+(mz-47)*(b+theta+grade))+47*N*grade
 else:
  other=-fall(176,236)
  limit=degrees(1.55/76)
  mom=gn*mw*(my+34)
 assert other>0 and abs(degrees(theta))<limit
 emit(name,'tilt deg, other wheel lifted mm, travel limit deg',degrees(theta),other,limit)
 # CG displacement from slope of bed and longitudinal grade included.
 # Ignore second-order contact migration, lateral scrub and reaction torques at idle rollers.
 for bias in [-2000,0,2000]:
  drive=(mom+bias)/arm
  bridge=(241*drive-N*(y+c*z+5))/193
  nose=(N*(x+(grade+b)*z+206)-(X+206)*drive-264*bridge)/388
  heel=N-bridge-drive-nose
  assert min(drive,bridge,nose,heel)>0
  emit('pivot Nmm, surviving tire N, bridge, nose, heel, mu .60 cap N, demand N, applied mu needed',
    bias,drive,bridge,nose,heel,.6*drive,N*grade,N*grade/drive)
 emit('needed favorable pivot Nm for scalar balance, missing yaw couple Nm', (arm*N*grade/.6-mom)/1000,N*grade*(236-y-c*z)/1000)
# Bearing pair, approximate pure vertical force at tread center carried by two reactions.
# Both bearings in a common housing. See review text for load path limitations.
for lever in [236,258]:
 amp=(lever-158)/(203-158)
 emit('input LF + LB y mm, outboard bearing force ratio, N at C0=5kN, N at illustrative 3x',lever,amp,5000/amp,5000/(3*amp))
print('No dynamic, loaded roller, emergency stop or brake rating credit.')

