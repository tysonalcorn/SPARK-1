"""Rigid shaft angular screening and secondary restraint. Sensitivities, no test data."""
import math as m,csv
from itertools import product
def save(n,a):
 with open(n+'.csv','w')as f:
    w=csv.DictWriter(f,list(a[0])+['release'],lineterminator='\n');w.writeheader()
    for r in a:w.writerow(r|{'release':0})
A=[]
for name,D,R,C,C0,Mu in [('80H',.060,.0239,10400,16300,124),]:
 for Fr,Fa,M0 in ((280,242,62.32),(320,275,72)):
    M=M0+Fr*R
    E=Fr+2*M/D
    P0=E+.44*Fa
    for rpm in [3,5]:
        P=E+.45*Fa
        A.append(dict(stage=name,speed=rpm,Fr=Fr,Fa=Fa,M0=M0,M=M,maxM=Mu,P0=P0,fs=C0/P0,Peq=P,fw=3,hours=(C/(P*3))**(10/3)*1e6/60/rpm if C else 'uncredited',dwell_deg=rpm*6*.15))
save('bearing',A)
# HT-800 sorted nominal 1.59, inspect effective gap after finishing. No foam in bypass load path.
A=[]
for drift,gap,raw,stack in product([.10,.25,.45,1.25],[1.20],[1.54,1.64],[.05,.12]):
 v=111/m.hypot(111,76)
 d=drift*v+20*m.tan(m.radians(.12))+.04 # angular + guide compliance
 A.append(dict(guide_mm=drift,raw_mm=raw,datum_error=stack,residual=gap-d-stack,high_pct=100*(1-(gap-d-stack)/raw),low_pct=100*(1-(gap+d+stack)/raw),clamped_lo=100*(1-(gap+stack)/raw),clamped_hi=100*(1-(gap-stack)/raw)))
save('pads',A)
# Radial guard screen opposed coaxial surfaces. Source dimensions do not guarantee eccentricity.
A=[]
for case,rad,ax,tilt,edge,tool in [('goal',.10,.15,.08,.12,.025),('drift',.2,.3,.2,.20,.06),('R49L',.4,.61,.2,.28,.06)]:
 for dt in [0,40,65]:
    alu=47.9*23.6e-6*dt; petg=149.5*80e-6*dt
    dr=rad+2*tool+20.5*m.tan(m.radians(tilt))+alu
    dz=ax+2*tool+48*m.tan(m.radians(tilt))+alu
    rim=5.1-ax-149.5*m.tan(m.radians(tilt))-edge-.12-80*80e-6*dt
    A.append(dict(case=case,dT_K=dt,rad_min=1-dr,rad_max=1+dr,hem_min=.8-dz,hem_max=.8+dz,lip_min=1-dz,overlap=6-dr,free_rim=rim,seam_if_fixed=2*149.5*m.sin(m.radians(.245))+2*edge,seam_thermal_open=2*149.5*m.sin(m.radians(.245))+2*edge+2*petg,split_max=1.3+2*edge))
save('limits',A)
A=[]
# Opposed stops. Force during a sudden constant acceleration and linearly increasing elastic force.
for gap,crush,L in product([.8,1.2,1.81],[.1,.5,1.0],[10,25,60]):
 F=242;M=62320;peak=2*F*(1+gap/crush);up=peak+M/76;down=peak+M/92
 A.append(dict(gap=gap,crush=crush,contact_mm=L,drop_J=F*gap*.001,peak_N=peak,upper_N=up,upper_lip_MPa=6*up*7/(L*3.3**2),hat_MPa=6*up*7/(L*3**2),lower_N=down,flange_MPa=6*down*9/(L*4**2),one_tie_MPa=up/14.2))
save('arrest',A)
# Actual geometry differs from machine screw tolerances. Ideal full threads subtract 2 pitches total and stack allowance.
A=[]
for k,L,grip,p,s,t in [('M4_shoulder',16,146.1-m.hypot(76,111)-6,.7,.55,12),('M3_seat',10,3.55,.5,.45,8),('M4_shoe',16,8,.7,.60,12),('M4_crown',12,3.78,.7,.35,9.30),('M5_through',105,100.2,.8,1.4,0)]:
 A.append(dict(feature=k,grip=grip,L=L,p=p,depth=t,tolerance=s,entry=L-grip,min_full=L-grip-2*p-s if t else 5.2-2*p,tip_margin=t-L+grip-s if t else L-grip-s))
save('thread',A)
