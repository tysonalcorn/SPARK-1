"""SPARK-1 R54 S49F digital review. In report/ with CadQuery 2.7. Nothing here controls equipment."""
from pathlib import Path
from math import fsum,sin,cos,radians,degrees,asin
import csv,hashlib,io,zipfile
import cadquery as cq
p=Path('../S49F/studies/s49')
n=Path('../native')
def read(x):return list(csv.DictReader(x.open()))
def table(s):return read(p/(s+'.csv'))
def obs(x):return table('out/'+x)
def vol(a,b):return sum(abs(c.Volume())for c in a.intersect(b).Solids())
def bbox(a):
 b=a.BoundingBox()
 return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def old(z):
 with zipfile.ZipFile(z)as f:
  return dict(zip(f.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(f.read('assembly.brep'))).Solids(),strict=True))
def restore():
 if not n.is_dir():return old(p/'out/S49F.zip')
 M={}
 for f in read(n/'parts.csv'):
  a=(n/f['file']).read_bytes()
  assert a.isascii() and hashlib.sha256(a).hexdigest()==f['sha256']
  S=cq.Shape.importBrep(io.BytesIO(a)).Solids()
  assert len(S)==int(f['solids'])and all(s.isValid()for s in S)
  M.update({(f['file'],i):s for i,s in enumerate(S)})
 R=read(n/'order.csv')
 Q={r['id']:M.pop((r['file'],int(r['solid_index'])))for r in R}
 assert not M and len(Q)==len(R)==2208
 assert [r['id']for r in R if r['visible']=='0']==['D24_exclusion','S25_dummy'] or set(r['id']for r in R if r['visible']=='0')=={'D24_exclusion','S25_dummy'}
 return Q
cq.Shape._bool_op.__defaults__=(False,)
Q=restore()
visible={r['id'] for r in obs('installed')}
assert set(Q)-visible=={'D24_exclusion','S25_dummy'} and len(visible)==2206
B=[bbox(Q[k])for k in sorted(visible)]
dims=[max(b[i+3] for b in B)-min(b[i] for b in B)for i in [1,0,2]]
print('width length height mm',*map(lambda x:round(x,4),dims))
assert max(abs(a-b)for a,b in zip(dims,[629.7,630,1219.2]))<1e-3
if (p/'in/S48.zip').exists():
 A=old(p/'in/S48.zip')
 panel=[r['id'] for r in obs('installed')if int(r['panel'])]
 assert len(panel)==493
 assert all(abs(Q[k].Volume()-A[k].Volume())<1e-3 and max(abs(i-j)for i,j in zip(bbox(Q[k]),bbox(A[k])))<1e-4 for k in panel)
 print('S48 vs F matching skin occurrence IDs / bounds / volumes',len(panel))
L={r['id']:r for r in obs('ledger')}
assert len(L)==2244 and set(k for k,r in L.items() if r['off_model']=='False')==set(Q)
def moment(rows):
 m=fsum(float(r['kg'])for r in rows)
 return [m]+[fsum(float(r['kg'])*float(r[i])for r in rows)/m for i in 'xyz']
tot=moment(list(L.values()))
print('mass x y z',*tot,'off-solid',fsum(float(r['kg'])for r in L.values() if r['off_model']=='True'))
M=obs('mass')
assert abs(tot[0]-float(M[3]['kg']))<1e-6
print('retained stationary fraction of apparent saving', (float(M[2]['kg'])-tot[0])/(float(M[0]['kg'])-tot[0]))
O={r['id']:r for r in table('in/ledger')}
delta=fsum(float(r['delta'])for r in table('in/mech/overlay_ledger')[1:7])
delta+=fsum(float(O[k]['kg'])-float(L[k]['kg'])for k in ('D_sled','U_sled','D_floor','U_floor'))+.11818683-.11731744
delta+=fsum(float(r['mm3'])*2.7e-6-float(L[r['id']]['kg'])for r in obs('mechanical-sensitivity') if '_strap' in r['id'])
H={r['model']:float(r['kg'])for r in table('in/head/mass')if r['basis']=='head'}
for r in obs('combined'):
 adds=[float(t['kg'])for t in table('in/ee/changes')if t['option']==r['electrical']]
 v=tot[0]+delta+sum(adds[1:])+4*(float(r['module_kg'])-5)+(H['locked']-H['inert'] if r['head']=='yaw comparison'else 0)
 assert abs(v-float(r['kg']))<1e-6,(v,r)
 if float(r['module_kg'])==5: print(r['electrical'],r['head'],round(v,6),'kg. Per-drive margin g',round((110-v)*250,4))
drawer=[L[r['id']]for r in obs('handled-ids')if r['scope']=='front drawer']
print('drawer',len(drawer),*moment(drawer))
m,x,y,z=moment(drawer+[dict(kg=2.1,x=226,y=0,z=313)])
assert abs(m-5.30079747)<1e-6
print('with relocated safety reserve kg,X,Y,Z',m,x,y,z)
g=9.80665;F=3*g*m
front=(F*(x+62)+.5*g*m*(z-240))/124
print('fore/aft N',front,F-front,'single runner Nm',.05*F,'static gravity moment at x78',m*g*(x-78)/1000)
print('plate proxy tip mm',2.1*g*3*148**3/(3*69000*78*(4**3)/12))
trials=0
for t in obs('errors'):
 u,a,d,b=[float(t[k])for k in ('lateral','roll_deg','dockZ','per_face')]
 fit=min(.85-u-b,.9-146*sin(radians(a))-2*b,.45-b,1-d-b,1.5-d-b,3.4-u)>1e-6
 assert int(t['clear_subtest'])==fit
 trials+=fit
print('rigid stack positive',trials,len(obs('errors')))
R=cq.importers.importStep(str(p/'exchange/Receiver-study.step')).val().Solids()
assert len(R)==2 and all(r.isValid() for r in R)
print('receiver runners',*[tuple(round(v,3)for v in bbox(r)) for r in R])
for stroke in [0,.1,1]:
 for low in [0,.4]:
  a=degrees(asin((1+low)/(204+stroke)))
  def pitch(k):return Q[k].translate((stroke,0,0)).rotate((78,0,240),(78,1,240),a)
  tray=pitch('tray49')
  heel=[vol(tray,Q['rail49_'+s+'0'])for s in 'LR']
  abut=[vol(pitch('dog49_'+s),Q['rail49_'+s+'1'])for s in 'LR']
  gaps=[tray.distance(r.translate((0,0,-low)))for r in R]
  print('stroke mm,dock low mm,angle deg,heel mm3/side,abutment mm3/side,runner gap mm',*[round(v,6)for v in [stroke,low,a,*heel,*abut,*gaps]])
  assert (min(heel)>0)==(low>.3) and max(gaps)<1e-5
  if stroke>=.1:assert max(abut)<1e-6
for h in [.9,.7]:
 lo,hi=0,.02
 for _ in range(60):
  t=(lo+hi)/2
  if 148*sin(t)+4*(cos(t)-1)>h: hi=t
  else:lo=t
 print('throat, limiting pitch deg, first nose drop, downward dock margin',h,degrees(t),204*sin(t),204*sin(t)-1)

