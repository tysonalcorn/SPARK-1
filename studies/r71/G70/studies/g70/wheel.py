# SPDX-License-Identifier: MIT
"""Original analytic solids. Installed dimensional study, no supplier CAD."""
from geom import *
from math import cos,sin,pi
labels=('LF','RF','LB','RB')
def pt(r,a):return (r*cos(a*pi/180),75+r*sin(a*pi/180))
def circ(q,r,a=0):return [pt(r,a+360*i/q)for i in range(q)]
def hs(part,points,y,end,r):
 return part.cut(*[CY(x,y-.1,z,r,end-y+.2)for x,z in points])
def VC(x,y,z,r,length):return cq.Solid.makeCylinder(r,length,(x,y,z))
def base():
 # local +Y points to the exterior. Catalog geometry represented by reservation solids.
 P={}
 def add(k,t):
  assert t.isValid() and len(t.Solids())==1,(k,len(t.Solids()))
  P[k]=t
 def c(k,r,y,ye,b=0):
  add(k,hub(0,y,75,r,b,ye-y) if b else CY(0,y,75,r,ye-y))
 def thread(k,positions,y,y2,r,hr,head,d=1):
  for i,(x,z)in enumerate(positions):
   a=CY(x,y,z,r,y2-y)
   if head:a=a.fuse(CY(x,y2 if d>0 else y-head,z,hr,head))
   add(k+str(i),a)
 # Robot actuator with conservative round body and exact published PCDs
 stat=circ(8,49,22.5);rot=circ(6,15.18,30)
 body=CY(0,85.2,75,53,42)
 add('RS03',hs(body,stat,119.2,127.2,2))
 add('output',hs(CY(0,127.2,75,35.5,14.6),rot,135.8,141.8,2))
 # radial exit toward center of wheelbase, 18W x15 deep plug reservation, not OEM overmold
 add('plug',box(-74,89,66,22,15,18).cut(body))
 # fixed mounting flange clear of rail at |Y|147
 ears=[(a,75+b)for a in (-30,30)for b in (-29,29)]
 motorplate=hs(hub(0,127.2,75,53,36.5,6),stat,127.2,133.2,2.3)
 # annular plate must cover ear seats
 motorplate=hs(motorplate,ears,127.2,133.2,2.5)
 add('motorplate',motorplate)
 thread('caseM4_',stat,121.2,133.2,2,3.5,4)
 thread('rotM4_',rot,136.8,146.8,2,3.5,4)
 # central bolt restrains rim against the bearing spacers
 flange=hs(CY(0,141.8,75,21,5),rot,141.8,146.8,2.25)
 shaft=flange.fuse(CY(0,146.8,75,10,102.7)).cut(CY(0,225,75,4,26))
 slot=box(6.5,231,72,6.3,17,6)
 add('shaft',shaft.cut(slot));add('key',slot)
 add('spacerA',hub(0,146.8,75,11.2,10,4.5).fuse(hub(0,151.3,75,11.8,10,2.7)))
 c('B1',21,154,166,10);c('B2',21,181,193,10)
 c('spacerB',11.8,166,181,10)
 c('spacerC',11.8,193,230.05,10)
 # two end caps, inboard lip and brake seat supply positive outer race restraint
 b=box(-36,154,40,72,39,80).cut(CY(0,153,75,21,13),CY(0,181,75,21,13),CY(0,165,75,19,17))
 cap=hs(box(-36,151,40,72,3,70).cut(CY(0,150,75,19,5)),ears,151,154,2.7)
 add('inner_cap',cap)
 # stand-offs across annular interface
 for i,(x,z)in enumerate(ears):add('pillar'+str(i),hub(x,133.2,z,4.7,2.7,17.8))
 b=hs(b,ears,154,193,2.7)
 for x,z in ears:b=b.cut(CY(x,188, z,4.6,6))
 thread('bridgeM5_',ears,128,188,2.5,4.25,5,1)
 # Joint axes at lower face of rail. Holes in rail produced in assembly code
 foot=[(x,y)for x in [-22,22]for y in [162,184]]
 for i,(x,y)in enumerate(foot):
  b=b.cut(VC(x,y,105,3,16))
  add('tie'+str(i),VC(x,y,106.8,3,64).fuse(VC(x,y,170.8,5,6)))
 # four separate cover screws
 rear=[(x,75+z)for x in [-31,31] for z in [-40,40]]
 b=b.fuse(*[box(x-5,181,30,10,12,12) for x in (-31,31)]).clean()
 b=hs(b,rear,182,193,2)
 # Outer cap with 6 x M3 from behind, reach 3 mm, creates service issue through solid carrier
 brake=circ(6,37.5,30);arm=circ(3,38,30);relief=circ(3,38,90)
 cap=hs(hub(0,193,75,43.8,19,6),brake,193,199,1.7)
 cap=cap.fuse(*[box(x-5,193,z-5,10,6,10) for x,z in rear], *[box(x-5,193,(97 if z>75 else 34),10,6,19) for x,z in rear]).clean()
 cap=hs(cap,rear,193,199,2.3)
 for x,z in rear:cap=cap.cut(CY(x,195, z,4.1,5))
 for x,z in ears:b=b.cut(CY(x,188,z,4.6,6))
 for x,z in brake:
  b=b.cut(CY(x,189.8,z,3.15,4))
 add('outer_cap',cap.cut(box(-50,192,119,100,10,4)));add('bearing_block',b)
 thread('flangeM4_',rear,183,195,2,3.5,4)
 thread('fieldM3_',brake,193,202,1.5,2.75,3,-1)
 # OEM seat, stator and rotor. Front relief gauge is inside the rotor envelope.
 field=hub(0,199,75,42.75,20,3.5).fuse(hub(0,202.5,75,45,20,23.2))
 add('field',hs(field,brake,199,202,1.5))
 add('pigtail',box(-67,200.5,73,25,4,4).cut(field))
 disk=hs(hub(0,226.05,75,45,23,4),arm,226,230.1,2.7)
 add('armature',disk)
 # Four millimetre armature envelope includes small hardware, fixation reserved only.
 thread('discM5_',arm,226.2,238.2,2.5,0,0)
 # keyed center and 3mm nonmagnetic barrel. pilot, web, and counterbores
 rim=hub(0,207,75,50,47,50).fuse(hub(0,230.05,75,44,10,19.95),hub(0,235,75,47,44,15)).clean().cut(slot)
 rim=hs(hs(rim,arm,230.05,238.2,2.5),relief,230.05,234.05,5.25)
 add('rim',rim)
 c('BTH',75,207,257,50)
 c('clamp',17,250,254,4.2)
 thread('lockM8_',[(0,75)],232,254,4,6.5,8)
 return P,foot
def move(k,p):
 sign=1 if k[1]=='F' else -1
 return (p if sign==1 else p.mirror('YZ')).translate((176 if sign==1 else -198,0,0)).mirror('XZ') if k[0]=='R' else (p if sign==1 else p.mirror('YZ')).translate((176 if sign==1 else -198,0,0))
def frame(foot):
 ctx=inputs()
 for sign in (1,-1):
  id='R'+str(sign)
  for x0 in [176,-198]:
   for x,y in foot:ctx[id]=ctx[id].cut(VC(x0+x,sign*y,119,3.4,53))
 return ctx
def mk():
 P,foot=base()
 return P,{k+'_'+j:move(k,v) for k in labels for j,v in P.items()},frame(foot)
def hitmap(P,four,ctx):
 out1=[]
 for (k,v),(j,t)in list(combinations(P.items(),2))+list(product(four.items(),ctx.items())):
  a=dims(v);b=dims(t)
  if min(np.minimum(a[3:],b[3:])-np.maximum(a[:3],b[:3]))<=1.e-6:continue
  val=clash(v,t)
  out1.append(dict(name=k,other=j,category='fixed'if j in ctx else 'internal_once',mm3=val,overlap=int(val>.00001)))
  if val>.00001:print(k,j,round(val,3))
 save('contacts',out1)
if __name__=='__main__':
 pin();P,Q,C=mk();hitmap(P,Q,C)
 emit('station',P)
 emit('four',Q|{k:v for k,v in C.items() if k in ('R-1','R1')})

