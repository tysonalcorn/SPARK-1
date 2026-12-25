"""Reactions and conditional support sensitivities. Digital only, mm N kg."""
from pathlib import Path
from math import sqrt,radians,tan
import csv
import sys
from scipy.spatial import ConvexHull
import numpy as np
if not __debug__:raise RuntimeError('Enable assertions')
g=Path(sys.argv[1]).resolve()
src=Path(sys.argv[2])
out=Path(sys.argv[3])
def read(f):
    return list(csv.DictReader(f.read_text().splitlines()))
def save(name,rows):
    with (out/(name+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows({k:round(float(v),7) if isinstance(v,(float,np.floating)) else v for k,v in row.items()}for row in rows)
def m4(m,pos):
    return np.array([1,*pos])*m
def mass(rows,alt=False):
    return sum((m4(float(r['volume'])*7.85e-6 if alt else float(r['kg']or 0),map(float,r['center'].split()))for r in rows),np.zeros(4))
car=read(g/'results/carrier.csv')
fix=read(out/'hardware.csv')
rail=read(src/'parts.csv')
moving=mass([r for r in car if r['scope']=='swap'])
tool=mass([r for r in car if r['scope']=='shop' and r['id']!='support'],True)
heels=mass([r for r in fix if r['scope']=='vehicle'])
old=sum(float(r['kg']) for r in rail if r['id'] in ['runner_L','runner_R'])+sum(float(r['kg'])for r in car if r['id'].startswith(('arch_', 'liner_')))
inc=heels[0]-old
bench=mass([r for r in fix if r['scope']!='vehicle'])
print('moving',moving[0], 'carrier',moving[0]-4.5,'fork',tool[0],'new vehicle',inc,'bench excl fork & datums',bench[0])
assert abs(moving[0]-5.9054613)<1.e-6 and .02<inc<.065
cases=[('G35',moving),('G35+lead',moving+m4(.5,[130,60,370])),('fixture',moving+tool),
       ('fixture+lead',moving+tool+m4(.5,[130,60,370]))]
entries=[]
for name,m in cases:
    x,y,z=m[1:]/m[0]
    entries.append(dict(stage=name,kg=m[0],x=x,y=y,z=z,gravity_N=m[0]*9.80665,release=0))
save('masses',entries)
# Inset contact stripes 3 mm from edges. Avoid crediting counterbored centers.
zones={'heel':(-108,-78,66),'rear':(-38,-22,88),'front':(18,34,88),
       'A':(45,575,37),'BR':(82,574,-87),'BL':(82,574,87)}
faults={'baseline':[], 'bed':['A'], 'both cages':['BL','BR'], 'left':['BL'], 'right':['BR'],
        'rear':['rear'],'front':['front'],'heel':['heel'],
        'bed without vehicle contact':['BR','BL','rear','heel','front'],
        'common bench':['A','BR','BL']}
outcomes=[]
for name,lost in faults.items():
    for dx in range(406):
        points=[]
        for k,(a,b,yy)in zones.items():
            if k in lost:continue
            x0=max(a+3,dx-112)
            x1=min(b-3,dx+132)
            if x1<=x0:continue
            yvals=(yy,)if k in ('BL','BR') else (-yy,yy)
            for y in yvals:points.extend([(x0,y),(x1,y)])
        eq=ConvexHull(points).equations if len(points)>=4 and len(set(y for _,y in points))>=2 else None
        for stage,M in cases:
            W=M[0]*9.80665
            x,y,z=M[1:]/M[0]
            if eq is None:
                clear=['']*4
            else:
                raw=-eq[:,2]-eq[:,:2]@np.array([x+dx,y])
                tol=3+abs(z-249)*tan(radians(1))
                A=abs(eq[:,:2])
                clear=[float(min(raw-A@v))for v in ((0,0),(tol+20*56/W,tol+5*56/W),(tol+20*56/W,tol+15*56/W),(tol+20*56/W,tol+25*121/W))]
            outcomes.append(dict(fault=name,dx=dx,stage=stage,static=clear[0],guarded=clear[1],side_pull=clear[2],high_snag=clear[3],release=0))
save('track',outcomes)
summary=[]
for k in faults:
    for col in ('static','guarded','side_pull','high_snag'):
        r=[o[col] for o in outcomes if o['fault']==k]
        summary.append(dict(fault=k,variant=col,stations=len(r),unsupported=sum(v==''or v<=0 for v in r),
                        no_surface=r.count(''),least_mm=min(v for v in r if v!=''),release=0))
        if col=='guarded':print(summary[-1])
save('retention',summary)
# End-on floor profile, quasi-static ideal contact. Flat until moment exits
# last lip, front dips onto support. Evaluate two extreme pressure centers.
# Capped case rolling depth checks follow separately.
ramps=[]
for lip in [34,-22]:
    for drop in [.2,.3,.4,.5,.6,.95]:
        for d in range(406):
            rear=d-115
            front=d+135
            lower=0
            pivot=lip
            if rear>lip:
                pivot=rear
                lower=min(drop,.9*(rear-lip)/4)
            def low(x):
                return lower+(x-pivot)*(drop-lower)/(front-pivot)
            # Critical linear gaps at metal or liner corners. Approximation
            # retains projected X and vertical lid offset. No rotational BREP credit.
            crown=[]
            underside=[]
            for edge in [-22,34]:
                if edge>lip:continue
                for x0 in [edge-16,edge,edge+4]:
                    x=max(x0,rear)
                    if x>edge+4:continue
                    if x<=edge+4 and x<=front:
                        underside.append(.9*max(0,x-edge)/4-low(x))
                    x=max(x0,rear+2)
                    if x<=edge+4 and x<=front-2:
                        crown.append(1+low(x))
            theta=(drop-lower)/(front-pivot)
            for label,M in cases:
                W=M[0]*9.80665
                cx=M[1]/M[0]+d
                for fx in [-20,0,20]:
                    pivoted=cx+56*fx/W>lip
                    ramps.append(dict(lip=lip,z_gap=drop,dx=d,load=label,axial_N=fx,pivoted=int(pivoted),
                        slope_mrad=theta*1000 if pivoted else 0,front_sink=drop if pivoted else 0,
                        lid_gap=min(crown) if pivoted and crown else (1 if crown else ''),
                        ramp_gap=min(underside) if pivoted and underside else (0 if underside else ''),
                        ramp_excess=max(0,drop-.9),release=0))
limits=[]
for lip in [34,-22]:
    for drop in [.2,.3,.4,.5,.6,.95]:
        tab=[row for row in ramps if row['lip']==lip and row['z_gap']==drop]
        limits.append(dict(lip=lip,z_gap=drop,count=len(tab),worst_slope_mrad=max(r['slope_mrad']for r in tab),
                     low_lid_gap=min(r['lid_gap']for r in tab if r['lid_gap']!=''),
                     ramp_error=min(r['ramp_gap']for r in tab if r['ramp_gap']!=''),
                     return_headroom=.9-drop,gate=0))
save('ramps',limits)
# Steel blades and independent mount. Full central platform carries the entire vertical load. The rigid anchor ideal ends at the worktop.
beams=[]
W=entries[-1]['gravity_N']
for b in [80]:
    for L in [268,150,80]:
        E=200000.
        I=b*19.5**3/12
        k=3*E*I/L**3
        own=b*20*268*7.85e-6*9.80665
        for h in [-1,0,.1,.2,.4,.6]:
            F=3*W if h<0 else W*(1+sqrt(1+2*k*h/W))
            M=F*L+own*134
            tension=M/(467-313)
            beams.append(dict(width=b,reach=L,gap=h,k_N_mm=k,N=F,M_Nm=M/1e3,
                          fiber_MPa=M*9.75/I,end_mm=F/k+own*268**3/(8*E*I),
                          M6_at_467_N=tension,thread_nominal_MPa=tension/20.1,
                          base_reaction_N=tension+F+own,release=0))
save('beams',beams)
loads=[]
for n in [5,15,20,3*W]:
    loads.append(dict(force_N=n,stop_M8_root5p9MPa=32*n*20/(np.pi*5.9**3),
                     axial_M8_group_N=n*(303-229)/206,direct_shear_M8_MPa=n/36.6,
                     axial_M4_floor_hole_MPa=n/(4*2),pin_bearing_MPa=n/80,
                     roller_equiv_ramp_N=n*.9/4,release=0))
save('joints',loads)
print('max mrad, min roof',max(r['worst_slope_mrad']for r in limits if r['z_gap']<=.6),
    min(r['low_lid_gap']for r in limits if r['z_gap']<=.6))

# Entire vertical demand on one backup shoe. Two lower-bound gross sections
# have a continuous lower web. Ignores roll, stress concentration, foundation
# movement, and preload. K is a sensitivity, not a bound for impact force.
catch=[]
armweight=9.80665*sum(float(r['kg'])for r in fix if r['id']=='cage_L')
E=69000.
I1=23*19.5**3/12
I2=7*40**3/12
for L in (231,145,80):
    nose=max(0,L-173)
    k=3*E/(nose**3/I1+(L**3-nose**3)/I2)
    for h in [-1,0,.1,.2,.4,.6]:
        F=3*W if h<0 else W*(1+sqrt(1+2*k*h/W))
        bend=(F*L+armweight*231)
        # Bound all fixture self-weight at overhang for a screening moment.
        tension=bend/230+(F+armweight)*32/23
        catch.append(dict(reach=L,gap=h,k_N_mm=k,N=F,bend_Nm=bend/1000,
                      nose_MPa=(F+armweight)*nose*9.75/I1,web_MPa=bend*20/I2,
                      tip_mm=F/k,M8_N=tension,tensile_MPa=tension/36.6,
                      seat_N=tension+F+armweight,release=0))
save('catch',catch)
# Influence on earlier whole-body mass and rolling estimate. No assumed
# equality between existing and newly proposed wheel mass or rated power.
deltas=[]
for r in read(g/'results/mission.csv'):
    if r['kind']!='cassette':continue
    kg=float(r['kg'])
    w=float(r['scaled_W'])
    deltas.append(dict(case=r['case'],allowance=r['margin_hardware_kg'],old_kg=kg,net_add_kg=inc,
                  new_kg=kg+inc,new_W=w*(kg+inc)/kg,release=0))
save('delta',deltas)
