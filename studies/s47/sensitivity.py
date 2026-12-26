# SPDX-License-Identifier: MIT
"""Design challenges for independent review. No rating or release."""
from pathlib import Path
import math as m,csv,zipfile
from collections import Counter
def read(p):return list(csv.DictReader(open(p,newline='')))
def wr(name,columns,records):
 with open('results/'+name+'.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(columns.split());w.writerows(records)
def vec(r,kg='kg'):
 x=float(r[kg]);return [x]+[x*float(r[a]) for a in 'xyz']
def plus(*vs):return [sum(q)for q in zip(*vs)]
def sumfile(path):return plus(*(vec(r)for r in read(path)))
n,w=[vec(i) for i in read('results/loaded.csv')if i['case']=='park']
b=sumfile('results/bridge-mass.csv');f=plus(*(vec(i)for i in read('results/key-delta.csv') if i['id'].startswith('D')))
j=read('results/EE48-hypothesis.csv')[0];u=[float(j[x])for x in ('delta_kg','kgmm_x','kgmm_y','kgmm_z')]
d=sumfile('results/moved-key-mass.csv')
r=sumfile('results/relief-mass.csv')
skin=sumfile('results/skin-removal-mass.csv');mix=[('630 fitted reference',n),('630 low bridge trial',plus(n,b)),('630 bridge plus panels',plus(n,b,skin)),('714 dual B48',w),('714 D52 incompatible original',plus(w,u)),('714 D52 revised stop',plus(w,u,d,r))]
masses=[];sensitivity=[]
for tag,v in mix:
 kg=v[0];x,y,z=[i/kg for i in v[1:]];masses.append([tag,kg,x,y,z,kg-20,kg+8,110-kg,0])
 for a in (0,.05,.10):
  for sd in (-1,0,1):
   F=(x+a*z+202)/378;R=(236-y+sd*.05*z)/472;fr=min(F,R)
   lost=2*(F+R-1)/m.hypot(1/189,1/236)
   for name,q in [('distributed',F*R),('upper',fr)]:
    t=kg*9.80665*1.5*(q*m.sqrt(6.35*(135-6.35))*.001+.055*.0675)
    sensitivity.append([tag,a,sd*.05,name,q,t,23.6-t,lost,0])
wr('configurations','case loaded_kg x y z exclude_four_5kg_gauges_kg substitute_four_7kg_kg to110_kg release',masses)
wr('load-shift','case forward_g right_g share front_right torque_Nm margin23p6_Nm signed_outside_lost_FR_mm release',sensitivity)
# Post-contact counterfactual. Roller touches 2 mm late. No useful reaction credited.
station=[]
for tag,v in mix[:3]:
 mass=v[0];x,y,z=[i/mass for i in v[1:]]
 for lift in (0,.05,.1):
  for eps in (0,.25,.5):
   p=(x+202+lift*z)/378+(236-y)/472-1
   arm=(25.2+202)/378+(236+224.2)/472-1
   F=mass*9.80665*p/arm
   for grow in [1,3,5]:
    U=F*grow
    for dia,bore,lever in [(30,12,90),(26,12,104),(20,0,20)]:
     bend=32*U*lever*dia/(m.pi*(dia**4-bore**4))
     station.append([tag,lift,eps,grow,F,U,dia,bore,lever,bend,0.7-eps,0.65-eps,4.35-eps,8.85-eps,0])
wr('roller-sensitivity','case forward_g registration_mm impact_multiple reaction_N challenge_N d bore lever_mm bend_MPa axial_gap_mm ring_radial_mm cap_overlap_mm washer_overlap_mm release',station)
# One outboard key at +/-47. Load fed by floor into two annular spigots. No friction.
D=[i for i in read('parts/cart_mass.csv')if i['id'].startswith('D')]
base=plus(*(vec(i)for i in D));alt=sumfile('parts/payload.csv')
keys=[]
for state,v in [('B48',base),('D52',alt)]:
 for x in [-47,47]:
  for acc in (1,3,5):
   y=v[0]*acc*9.80665;dx=abs(v[1]/v[0]-x)
   for model,offset in [('guide takes moment',0),('key only',dx)]:
    peak=y*(.5+offset/11)
    keys.append([state,x,acc,model,y,dx,peak,peak/(12*m.pi),peak/(8*5.5),peak/(2*4.38*5.5),peak*32*7*8/(m.pi*(8**4-4**4)),y/(3*19),y*(v[3]/v[0]-212.5)/1000,0])
wr('single-key','case x g yaw_path N eccentricity_mm high_pin_N shear_MPa bearing_MPa tear_MPa bend_MPa edge_MPa pitch_Nm release',keys)
print(masses)
# Explicit energy screen. No field predictions and no mixing branch charge.
e=[]
for i in read('parts/D_energy.csv'):
 if i['growth']=='3' and i['extra_wheel_coil']=='0' and int(i['n'])==1 and i['OC']=='48' and i['R']=='0.44' and i['route'] in ('mixed3','mixed4','survey'):
  u0,h=float(i['U_H20_Ah']),float(i['D_Ah'])
  e.append(['630 split',i['route'],i['demand'],i['minutes'],u0,h,12,5.4,12-u0,5.4-h,int(u0<=12 and h<=5.4),0])
for i in read('parts/mission.csv'):
 if i['source']=='B52' and i['Rph']=='0.12' and i['load']=='elastic'and i['legs']=='1' and i['route']in ('mixed3','mixed4','survey'):
  u0,h=float(i['U_Ah']),float(i['D_Ah'])
  for b in (15.6,18):
   e.append(['714 D52',i['route'],i['mode'],i['min'],u0,h,b,b,b-u0,b-h,int(u0<=b and h<=b),0])
wr('energy','architecture mission condition minutes upper_Ah drive_Ah upper_budget drive_budget upper_margin drive_margin demand_only release',e)
print('energy',len(e))

