# SPDX-License-Identifier: MIT
"""R50 dimensional corrections and installation order. Unreleased engineering overlay."""
from base47 import *
from math import cos,pi
import sys
def cy(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,(x,y,z),(0,1,0))
def hex_y(x,y,z,af,h):return cq.Workplane('XZ',origin=(x,y+h,z)).polygon(6,af/cos(pi/6)).extrude(h).val()
def screw_y(x,y,z,r,length,height,rad,af):
 return cy(x,y-length,z,r,length).fuse(cy(x,y,z,rad,height)).cut(hex_y(x,y+.5*height,z,af,height))
def screw_z(x,y,z,r,length,height,rad,af):
 return post(x,y,z-length,r,length).fuse(post(x,y,z,rad,height)).cut(cq.Workplane('XY',origin=(x,y,z+.5*height)).polygon(6,af/cos(pi/6)).extrude(height).val())
pfx='R50-' if '--seed'in sys.argv else 'bridge-'
def key(s):return pfx+s
D=load((out/'S47-narrow.zip').read_bytes())
N={};M=[];T=[];a0={r['part']:r for r in read(Path('parts/electrical-delta.csv').read_bytes())}
def put(k,t,rho=2.7,book=None):
 t=t.clean();assert len(t.Solids())==1 and t.isValid(),k
 N[k]=t
 if k in D:M.append([k,'retire metal',-D[k].Volume()*rho/1e6,*D[k].Center().toTuple(),0])
 if k in a0:
  q=a0[k];M.append([k,'retire allocation',-float(q['signed_kg']),q['x'],q['y'],q['z'],0])
 M.append([k,'new' if book is None else 'retained allowance',t.Volume()*rho/1e6 if book is None else book,*t.Center().toTuple(),0])
for k in ('support-62','support62'):
 q=a0[k];M.append([k,'retire allocation',-float(q['signed_kg']),q['x'],q['y'],q['z'],0])
# Positive annular capture. Independent of the central M12, common cheek remains.
for p,s in [('L',1),('R',-1)]:
 f=lambda t: flipped(s,t)
 x=25.2;z=42;w=f(D[p+'wall'])
 put(p+'backup_inboard',f(screw_y(x,-109.2,z,6,30,12,9,10).mirror('XZ')),7.85)
 put(p+'C47_spreader',f(cy(x,109.2,z,22,6).cut(cy(x,108,z,6.6,10))),7.85)
 cap=cq.Workplane(obj=bx(x-32,125.2,z-24,x+32,140.2,z+24)).edges('|Y').fillet(8).val()
 cap=cap.cut(cy(x,124,z,20.5,10.9),cy(x,134.8,z,15.65,7))
 for i,(X,Z) in enumerate([(x+a,z+b) for a in (-25,25) for b in (-14,14)]):
  w=w.cut(cy(X,114,Z,2.5,13))
  cap=cap.cut(cy(X,124,Z,2.85,18))
  put(p+'C47_seat'+str(i),f(screw_y(X,140.2,Z,2.5,25,5,4.25,4)),7.85)
 put(p+'C47_cap',f(cap))
 put(p+'wall',f(w))
# All 24 EE47 allocation rows replaced. Retain external DC24 gauges at the inherited coordinates.
for r in read(Path('ledger/input/EE47-dims.csv').read_bytes()):
 k=r['key']
 if r['case']=='A' and k.startswith('DC24'):put(k,bx(*map(float,r['aabb'].split())),book=float(r['kg']))
pl=bx(-132,-62,65,116,62,70)
for i,x in enumerate((-124,108)):
 j='transverse_'+str(i);tie=D[j]
 for y in (-54,54):
  tie=tie.cut(post(x,y,51,2.5,16),cq.Solid.makeCone(0,2.1,1.4,(x,y,49.6)))
  pl=pl.cut(post(x,y,64,2.9,9))
  put('C47deck'+str(i)+'_'+str(y),screw_z(x,y,70,2.5,16,5,4.25,4),7.85)
 put(j,tie)
for j in range(4):
 x=-112+57*j
 c=bx(x,-48,70,x+6,48,202) if '--seed'in sys.argv else bx(x,-54,70,x+6,54,189)
 for y in (-37,37):
  c=c.cut(post(x+3,y,69,1.5,11),cq.Solid.makeCone(1.25,0,1,(x+3,y,80)))
  pl=pl.cut(post(x+3,y,64,1.7,8))
  put('C47lug'+str(j)+'_'+str(y),screw_z(x+3,y,-65,1.5,12,3,2.75,2.5).mirror('XY'),7.85)
 put('cold'+str(j),c)
 put('iGVD'+str(j),bx(x+6,-47.5,83 if '--seed'not in sys.argv else 86,x+53.1,47.5,187.2 if '--seed'not in sys.argv else 190.2),book=.3)
 for s in (-1,1):put('J'+str(j)+str(s),bx(x+6,min(s*47.5,s*91),83 if '--seed'not in sys.argv else 86,x+53.1,max(s*47.5,s*91),187.2 if '--seed'not in sys.argv else 190.2),book=.055)
put('service_plinth',pl)
wr(key('mass'),'id action kg x y z release',M)
save(out/key('test.zip'),N)
print('overlay',len(N),'mass',sum(i[2]for i in M),flush=True)
A=D|N
cq.exporters.export(cq.Compound.makeCompound(list(N.values())),'exchange/'+key('test.step'))
P=cq.importers.importStep('exchange/'+key('test.step')).val().Solids()
assert len(P)==len(N)and all(m.isValid() and math.dist(m.Center().toTuple(),q.Center().toTuple())<.001 for m,q in zip(P,N.values()))
if '--seed' not in sys.argv:save(out/'S47-recovery.zip',A)
bad=verify(A,N,key('trial'))
B={k:bbox(t)for k,t in A.items()}
def test(tag,k,q,obs,delta,ignore=()):
 b=bbox(q);v=[]
 for i in obs:
  if i==k or i in ignore or not near(b,B[i]):continue
  a=common(q,A[i])
  if a>.0001:v.append(i+'='+str(round(a,4)))
 T.append([tag,k,delta,len(v),' '.join(v),0])
for p,s in [('L',1),('R',-1)]:
 for z in (.1,.69,.71,1,2):
  test('bolt lost stub moves out',p+'backup_stub',D[p+'backup_stub'].translate((0,z*s,0)),[p+'C47_cap'],z)
  test('inboard engaged',p+'backup_inboard',N[p+'backup_inboard'].translate((0,z*s,0)),[p+'C47_spreader'],z)
 for k,t in N.items():
  if k.startswith(p+'C47_seat'):
   x,_,z=t.Center().toTuple()
   q=flipped(s,cy(x,145.2,z,2.6,190))
   test('late driver',k,q,A,0);test('early driver',k,q,[p+'wall',p+'backup_stub',p+'C47_cap'],0)
 q=flipped(s,cy(25.2,0,42,5.84,97.2))
 test('inboard shaft',p+'backup_inboard',q,A,0)
sub={k for k in N if k.startswith(('cold','iGVD','J','C47lug','service_plinth'))}
early=[k for k in A if k.startswith(('Lwall','Rwall','transverse_','Ltie_','Rtie_','Lbackup','Rbackup','L_rail','R_rail','Lfore','Rfore','Laft','Raft'))]
for k,t in N.items():
 if k.startswith('C47deck'):
  x,y,_=t.Center().toTuple();q=post(x,y,75,3,230)
  test('deck late driver',k,q,A,0);test('deck staged driver',k,q,[j for j in early+sorted(sub) if not j.startswith('J')],0)
 if k.startswith('C47lug'):
  x,y,_=t.Center().toTuple()
  test('cold-offboard',k,post(x,y,0,2.15,62),sorted(sub),0)
 if k in sub:test('early top load',k,bx(*[q+(220 if j==5 else 0) for j,q in enumerate(B[k])]),early,220)
# Cold service sequence, disassembled and independently restrained. Continuous straight prism checks.
loose={k for k in D if k.startswith(('C47_','Lf_','Rf_','La_','Ra_')) or k[1:].startswith(('loom','guard','mates','flag'))}
for p,s in [('L',1),('R',-1)]:
 for n in (p+'a_1290',p+'f_1290'):
  b=list(B[n]);b[5]+=106
  stage=[k for k in A if (k not in loose or k.startswith('C47_')) and not k.startswith(('W9_'+p,'S25_','S45_','S46_','DC24'))]
  test('complete straight lift',n,bx(*b),[k for k in A if (k not in loose or k.startswith('C47_')) and not k.startswith('W9_'+p)],106)
  test('module block after USB removal',n,bx(*b),stage,106)
 for x in (-56,-26,42,72):
  q=flipped(s,cy(x,146,171,3.2,166))
  test('tray post late driver',str(x),q,A,0)
  test('post before tray',str(x),q,[k for k in A if k not in loose and not k.startswith(('W9_'+p,'P9_'+p,p+'_post',p+'_tray'))],0)
 for k in A:
  if k.startswith(p+'_post')and '_M4_'in k:
   x,y,_=A[k].Center().toTuple()
   test('tray before module',k,post(x,y,207.8,2,139),[j for j in A if (j not in loose or j.startswith('C47_')) and not j.startswith(('W9_'+p,'S25_','S45_','S46_','DC24'))],0)
wr(key('stages'),'test id travel_mm hits parts_mm3 release',T)
print('stage',len(T),[x for x in T if x[3]][-9:],flush=True)
