# SPDX-License-Identifier: MIT
"""Local S70-to-EE75 station changes, mm. No electrical connections."""
from pathlib import Path
import sys,csv,itertools,math
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
S,E=map(Path,sys.argv[1:])
def tab(path):
 with path.open()as f:return list(csv.DictReader(f))
def close(a,b,tol=1e-5):assert abs(a-b)<tol,(a,b)
def common(a,b):
 bo=BRepAlgoAPI_Common(a.wrapped,b.wrapped)
 assert bo.IsDone()
 return sum(x.Volume()for x in cq.Shape.cast(bo.Shape()).Solids())
def cad(path,rows):
 out={}
 for p,r in zip(cq.importers.importStep(str(path)).val().Solids(),rows,strict=True):
  out[r['id']]=p
  assert p.isValid()
  close(p.Volume(),float(r.get('volume')or r['read_mm3']))
  b=p.BoundingBox()
  want=map(float,r['bound'].split()) if 'bound'in r else [float(r[k])for k in 'xyzXYZ']
  for a,v in zip([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax],want):close(a,v)
 return out
def ee(key):return cad(E/(key+'.step'),tab(E/'tables'/(key+'.csv')))
local=cad(S/'exchange/D70.step',[r for r in tab(S/'out/native.csv') if r['format']=='D70.step'])
link=ee('link');service=ee('service');tools=ee('usbtool')
assert len(local)==24 and len(link)==len(service)==4 and len(tools)==3
for line,od in [('J',8.7),('U',6.5)]:
 rod=local['D70_'+line+'lead']
 run=rod.Volume()/(math.pi*(od/2)**2)
 close(run,417.0138332)
 for v in [.45,.5]:
  vols=[]
  for dx,dy in itertools.product([-v,v],repeat=2):
   o=rod.translate((dx,dy,0))
   vols.append(sum(common(local['D70_'+k],o)for k in ('comb','spacer')))
  assert all((vol>1e-6)==(math.sqrt(2)*v>.7) for vol in vols)
  print(f"{line} OD {od} mm, {run:.3f} mm centerline. Equal {v} mm X/Y errors, worst overlap {max(vols):.5f} mm3.")
for i in range(4):
 screw=local['D70_pin_'+str(i)]
 for err in [.19,.25]:
  v=sum(common(screw.translate((err,0,0)),local['D70_'+k])for k in ['comb','strap','spacer'])
  assert (v>1e-6)==(err>.2),(i,err,v)
print('Four screws clear 0.19 mm X displacement, bind at 0.25 mm.')
old={'D70_Jport','D70_Jmate','D70_Jtail'}
retain={k:v for k,v in local.items()if k not in old}
assert all(sum(common(a,b)for b in retain.values())<1e-6 for a in (link|service).values())
# Compare sliding fork to a socket which has NOT disengaged. Withdrawing fork
# alone demonstrates whether the model includes a positive shoulder.
fork=service['fork'];sock=link['socket']
assert fork.distance(sock)<1e-6
for dx in (-.01,0,.01):
 v=common(fork.translate((dx,0,0)),sock)
 assert (v>1e-6)==(dx!=0)
 print('Opposing cheeks X displacement %+.2f socket interference %.5f mm3.'%(dx,v))
for k in range(17):
 assert common(fork.translate((0,0,-k)),sock)<1e-6
assert fork.translate((0,0,-16)).distance(sock)>0
print('16 mm fork-only withdrawal at 1 mm samples clears the seated socket, demonstrating no modeled positive pull engagement.')
# Flat contact with no shoulder also on the USB side. Reaction under axial pull depends on clamping.
usb=service['usb_pull'];umate=retain['D70_Umate']
assert usb.distance(umate)<1e-6 and common(usb.translate((0,-.01,0)),umate)>0
close(link['plug'].BoundingBox().zmax,646)
assert link['neck'].distance(retain['D70_Jlead'])<1e-6
close(retain['D70_comb'].BoundingBox().zmin-link['plug'].BoundingBox().zmax,20)
close(retain['D70_comb'].BoundingBox().zmin-local['D70_Jport'].BoundingBox().zmax,2)
for r in tab(E/'tables/ring_tolerance.csv'):
 close(20-float(r['stack'])-19.1,float(r['margin']))
print('Control straight allowance 2 to 20 mm. Only 0.9 mm above the 19.1 mm comparison, before tolerances.')
# Installed-frame conclusions are sample-table checks, distinct from the imported local solids.
r={k['test']:int(k['hits'])for k in tab(E/'tables/connector.csv')}
for k in ['J','U']:
 assert r[k+'_sweep_16_pad_2']==0 and r[k+'_sweep_16_pad_4']>0
assert r['hand_-28']==r['hand_28']==2 and r['J_20']>0 and not r['U_20']
print('Host tables: 16 mm clears with 2 mm frame allowance, 4 mm allowance and fingers fail. At 20 mm J hits and U clears.')
print('No full body, latch, tooling force, retention, cable, termination or electrical approval.')
