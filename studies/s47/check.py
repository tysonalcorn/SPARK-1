# SPDX-License-Identifier: MIT
"""Replay service dependencies. Motion samples are for unpowered CAD inspection only."""
from base47 import *
from collections import Counter
D=load((out/'S47.zip').read_bytes())
J=get('keys')|get('stationary')|get('lips')
assert not verify(D,J,'install')
B={k:bbox(v)for k,v in D.items()}
F=dict(zip([q['id']for q in read(Path('parts/receiver.csv').read_bytes())],cq.Shape.importBrep('parts/receiver.brep').Solids(),strict=True))
M={'screw','index','lockcheck','crosshead','coupling-121','coupling89'}
assert M<=set(F)
rows=[];fail=[]
def test(s,stage,item,q,obs,d,res=True):
 nearN=0;hit=[];box=bbox(q)
 for k,t in obs.items():
  if k==item:continue
  c=B.get(k) if t is D.get(k) else bbox(t)
  if not near(box,c):continue
  nearN+=1;v=common(q,t)
  if v>.0001:hit.append(k);fail.append([s,stage,item,d,k,v])
 rows.append([s,stage,item,d,len(obs),nearN,len(hit),' '.join(hit),0])
def close_group(s,lo=150):return {k:v for k,v in D.items()if (B[k][4]if s>0 else -B[k][1])>lo and B[k][5]>110 and B[k][2]<558}
for s,p in [(1,'D'),(-1,'U')]:
 flip=lambda q:flipped(s,q)
 full=close_group(s)
 live=full.copy()
 # D auxiliary vents need to clear first. Source cases retain ledges and control gauges.
 def move(stage,sub,vals):
  g={k:live.pop(k)for k in list(live) if sub(k)}
  assert g,stage
  for d in vals:
   for k,v in g.items():test(p,stage,k,v.translate((0,s*d,0)),live,d)
 if s==1:
  move('top screws',lambda k:k.startswith('AMrisers')and '_M4_'in k,[0,15,70])
  move('vent',lambda k:k.startswith('Dtop_'),[0,1,18,87,195])
 move('lid screws',lambda k:k.startswith(p+'lid_M4'),[0,1,15,27])
 for w in ('fore','aft'):
  k=p+w+'_cover'
  move(w,lambda t:t==k,[0,1,3,8,14,25,50,80,120,190,240])
 for j in [0,1.5,3,4,4.5,6]:
  test(p,'insulated pull','key',flip(bx(142+j,277,234,240+j,483,302)),live,j)
 move('beam bolts',lambda k:k.startswith(p+'beam_screw'),[0,20,80])
 move('beam',lambda k:k==p+'face_bar',[0,15,80])
 jig={'j'+k:flip(v)for k,v in F.items() if k not in M and not k.startswith('cap')}
 keys=[k for k in live if k.endswith('_dog')]
 assert len(keys)==2
 for k in keys:
  test(p,'receiver to stop',k,live[k],jig,'seat')
 live.update(jig)
 # Independent tool access. Check drive extension and lower handle separately.
 for x in [-47,47]:
  for j,X in enumerate((x-5.5,x+5.5)):
   k=p+'wing'+str(x)+'_M4x14_'+str(j)
   drill=flip(post(X,331.5,84.5,2.55,110).fuse(post(X,331.5,18,14,66.5)))
   test(p,'through dressed panel',k,drill,full,0)
   test(p,'driver with receiver',k,drill,live,0)
   for z in (0,8,18,36,75):test(p,'screw down',k,live[k].translate((0,0,-z)),live,z)
   del live[k]
 for k in keys:
  q=live.pop(k)
  for z in [0,1,3,6,8.5,11]:test(p,'dog lift',k,q.translate((0,0,z)),live,z)
  for y in [0,1,6,16,40,80,170]:test(p,'dog off before gate',k,q.translate((0,s*y,11)),live,y)
 # Capture tests against translated tray shear edge. Remove normal gate contacts from this particular challenge.
 tray=live[p+'0tray']
 for y in [0,.80,1.20,1.35,1.36,1.6,2,4,6,8]:
  test(p,'tray if both standard gates lost','tray',tray.translate((0,s*y,0)),{k:D[k] for k in keys},y)
 for a in (0,.15,.30,.45):
  r=tray.rotate((0,250*s,211),(0,250*s,212),a)
  test(p,'tray yaw before impact','tray',r,{k:D[k]for k in keys},a)
 # Traverse with G47 detached foot stations. Maintain 1 mm separation to extended wings.
 for k in [p+'wing47',p+'wing-47',p+'0bed']:
  for dy in (0,0.8,1.2,2.5):
   test(p,'receiver offset',k,D[k].translate((0,dy*s,0)),jig,dy)
 print(p,len(rows),flush=True)
# Release check on the new cheek after the original fasteners are removed.
obs={k:v for k,v in D.items()if not k.startswith('S45_M4x30_')}
n='S46_return'
for d in [0,.25,1,3,5,10,18,35,52,86,105,160,210]:
 test('U','cheek',n,D[n].translate((0,-d,0)),obs,d)
for k in ['H27_key','G44_USB_grip','S25_tail','S25_sleeve']:
 for z in (0,1,3,6,12,25,40,80):
  test('U','grip relative to cheek',k,D[k].translate((0,0,z)),{n:D[n]},z)
wr('stages','side task item delta other_count nearby hits obstacles release',rows)
wr('contacts','side task item delta obstacle mm3',fail)
print(len(rows),Counter(i[1]for i in rows if i[6]),flush=True)

