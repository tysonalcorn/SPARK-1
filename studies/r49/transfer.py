"""EE46 installation and suspended transfer checks. No hardware control."""
from cad import *
import tempfile,math
e=source('SPARK-1-EE46-review.zip','b8b26bab458fc028f82e3b27d27b244fb20979f540132eec37e2b8e796cb25ae')
def tab(n):return table('hardware/electrical/ee46/'+n+'.csv',e)
parts={r['id']:r for r in tab('gauges/parts')}
fixed={}
with tempfile.TemporaryDirectory()as tmp:
 for n,qty in [('assembly',75),('fixture',24),('cart',31),('rack',39),('bend',3)]:
  file=Path(tmp)/(n+'.step')
  file.write_bytes(e.read('hardware/electrical/ee46/gauges/'+n+'.step'))
  group=cq.importers.importStep(str(file)).solids().vals()
  assert len(group)==qty
  if n in ('assembly','fixture'):
   for shape in group:
    bb=bounds(shape)
    ids=[key for key,r in parts.items() if max(abs(u-v)for u,v in zip(bb,map(float,r['bounds'].split())))<.001]
    assert len(ids)==1,(bb,ids)
    fixed[ids[0]]=shape
print('Five STEP files reimported with stated counts, independently matched',len(fixed),'unique locations')
cart={k:v for k,v in fixed.items() if parts[k]['group'] in ('cart','cap')}
assert len(cart)==31 and len(fixed)==99
mass=sum(float(parts[k]['g'])for k in cart)
x=sum(v.Center().x*float(parts[k]['g']) for k,v in cart.items())/mass
print('Capped moving kg and centroid X',mass/1000,x)
# Opposed runners are symmetric. All 3 offsets keep the centroid between opposed contacts in Y when occupied.
rails={k:bounds(v)for k,v in fixed.items() if k.startswith(('transfer','safety','runner_pad'))}
t=fixed['base']
a,_,z,b,_,_=bounds(t)
N=[]
for kind in ('runner_pad','safety','transfer','intact'):
 bad=[dx for dx in range(501) if not any(max(bb[0],a+dx)<=x+dx<=min(bb[3],b+dx) for k,bb in rails.items() if not k.startswith(kind))]
 # When the center is in the bridge between two occupied rails, use the projected support hull.
 uncovered=[]
 for dx in bad:
  contact=[(max(bb[0],a+dx),min(bb[3],b+dx)) for k,bb in rails.items() if not k.startswith(kind) and min(bb[3],b+dx)>max(bb[0],a+dx)]
  if not contact or min(p[0]for p in contact)>x+dx or max(p[1] for p in contact)<x+dx:uncovered.append(dx)
 print('Projection crossing with loss',kind,len(uncovered)*3,'of',501*3,'travel bounds',uncovered[:1],uncovered[-1:])
print('Free vertical clearance to guide parts')
for k in ('bracket_R','bracket_L','pin','tongue'):
 print('tow to',k,round(fixed[k].distance(fixed['tow']),6))
# A raised sweep needs a load path even where horizontal projection passes. The base underside alone is relevant.
for ang in (0,.35,.65):
 q=t.rotate((0,0,249),(1,0,249),ang).translate((0,1.1,1.25))
 print('At roll',ang,'reduced floor-to-runner minimum vertical clearance, entire stroke',round(bounds(q)[2]-max(r[5]for r in rails.values()),6))
 print('Minimum solid distance to occupied runners at 0, 185 and 500 mm', [round(min(q.translate((dx,0,0)).distance(fixed[k])for k in rails),5)for dx in [0,185,500]])
print('Contact if clevis translated 1.25 above unlifted tow, gap on lower ear',fixed['bracket_R'].translate((0,0,1.25)).distance(fixed['tow']))
print('Nominal clevis-to-tow gap after rigidly raising both',fixed['bracket_R'].distance(fixed['tow']))
print('At 3 g vertical, load N and mass moment at X229 Nm',mass*.003*9.80665,mass*.003*9.80665*(229-x)*.001)
# Geometric roll threshold for first bare sole-to-inner runner collision in the flat comparison.
for angle in (.35,.65):
 tilted=t.rotate((0,0,249),(1,0,249),angle)
 print('Flat, roll',angle,'overlap mm3',sum(touch(tilted,fixed[k])for k in rails if k.startswith('runner_pad')))

