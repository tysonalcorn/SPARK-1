# SPDX-License-Identifier: MIT
"""Simple equilibrium / dimensional challenges. All releases false, no contact capacity inferred."""
from fold import *
import itertools
r=pan()
# Midspan geometric second moment via a 1 mm shell slice and OCC volume inertia
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
G=GProp_GProps()
BRepGProp.VolumeProperties_s(r.wrapped,G)
iy=G.MatrixOfInertia().Value(2,2)/451-r.Volume()*451/12
z=r.Center().z
data=[]
for case,I,c,E,t in [('flat',159*3**3/12,1.5,69e3,3),('offset',iy,max(z-315,319.5-z),70e3,1.5)]:
 for F in [10,30,100,7.94659*9.80665*3]:
  L=440
  data.append([case,t,I,c,I/c,F,F*L*c/4/I,F*L**3/(48*E*I),0])
wr('bridge','profile t I_mm4 c Z_mm3 central_force_N stress_MPa displacement_mm release',data)
print('section',data[4],flush=True)
# Conservative single rail sees entire outboard moment and all of one lifting or compressive load.
table=[];carry=csvin(out/'handling.csv')
for k in ('front drawer','front plus safety provision'):
 row=next(r for r in carry if r['scope']==k)
 for mult in [1,2,3,5.5]:
  for s in [-1,1]:
   for step in [0,10,21,48,72,86,119,133,149,190,220,443]:
    # load vertical and 0.5 g X either way at the same time. Need rear uplift where reported negative. Local support only.
    m,x,y,z=(float(row[i])for i in ['kg','x','y','z'])
    g=9.80665;F=m*g*mult
    u=x+step+s*(z-240)*.5/mult
    p0=max(step-70,-70);p1=min(282+step,725)
    L0=173 if p0>=173 else p0
    # Unilateral projection on two receiver bars, plus primary vehicle guide lands only where overlapped.
    rx=max(p0,173)
    margin=min(u-rx,p1-u)
    last=min(p1,78)
    geom=min(u-(p0 if p0<last else rx),p1-u)
    Ry=min(50-y,50+y)
    failed=50-abs(y) # remaining single line still needs imposed overturning reaction
    e=F*(u-62)
    front=F+e/124;back=F-front
    table.append([k,mult,s,step,u,rx,p1,margin,geom,Ry,back if step==0 else '',front if step==0 else '',F*failed/1000,0])
wr('rests','case factor sign stroke effectiveX startRX endRX receiver_only_mm with_guides_mm Y_mm installed_rear_N installed_front_N single_bar_overturn_Nm release',table)
# Beam estimate for 4 mm forked tray weak 78 mm net width, cantilever length to virtual protective load.
tab=[]
for gravity in [1,3,5.5]:
 for mass,arm in [(2.10,148),(.516,198),(.51,60)]:
  I=78*4**3/12;F=mass*gravity*9.80665
  tab.append([mass,arm,gravity,I,F*arm*2/I,F*arm**3/(3*69000*I),0])
wr('cantilever','kg span factor I_mm4 sigma_MPa tip_mm release',tab)
# Gap and overlap tests from actual cross section. No compliance, tolerances are imposed.
a=[]
for eps,tilt,dock,wear in itertools.product([0,.2,.5,1],[0,.1,.2,.35,.5],[0,.4,1,1.5],[0,.1]):
 pch=146*math.sin(math.radians(tilt))
 inside=.85-eps-wear;slot=.90-pch-2*wear
 dd=.45-wear
 rr=1-dock-wear;cap=1.5-dock-wear
 overlap=3.4-eps
 a.append([eps,tilt,dock,wear,inside,slot,dd,rr,cap,overlap,int(min(inside,slot,dd,rr,cap,overlap)>1e-6),0])
wr('errors','lateral roll_deg dockZ per_face rail_width throat screw_crown RXland RXlip overlap clear_subtest release',a)
print('envelopes',sum(v[-2]for v in a),len(a),flush=True)

