# SPDX-License-Identifier: MIT
"""L26 review. Read-only arithmetic checks using Python 3 and sibling L26 tables."""
from pathlib import Path
from math import pi, sin, tan, asin, cos, atan, radians, degrees, sqrt, hypot, isclose
import csv
root=Path(__file__).resolve().parents[1]/'L26'
def rows(name):
    return list(csv.DictReader((root/(name+'.csv')).read_text().splitlines()))
def same(r,**vals):
    for key,n in vals.items():
        assert isclose(float(r[key]),n,rel_tol=1e-7,abs_tol=1e-8),(key,n,r[key])

# Rotating increment and combined-load sensitivity, including 350 g installation.
mass=4.479+sum(float(t['g'])/1000 for t in rows('base-mass') if t['rotation']=='head')
mass+=next(float(t['delta_kg']) for t in rows('S48-delta') if t['id']=='crown')+.35
radial=mass*9.81*hypot(4.5,4.5)
axial=mass*9.81*5.5
ecc=hypot(.05,.05)
mesh=4/.009/cos(pi/9)
print('kg, adverse torque Nm',mass,ecc*radial)
for r in rows('bearing'):
    if r['challenge']!='same_with_350g_installation': continue
    f=mesh*float(r['shock'])
    moment=radial*.1919+axial*ecc+f*.0336
    fs=16300/(radial+f+moment/.030+.44*axial)
    same(r,mass=mass,torque=radial*ecc,moment=moment,fs=fs)
    print('mesh multiplier, moment Nm, bearing static factor',r['shock'],moment,fs)
print('shock ratios at pinion contact, upper bearing static load',6.37/4,1370/(mesh*41.2/27))

# Work balance through free travel, followed by step braking at contact.
J=.09+70637e-9*80**2+13.964e-6*9**2
w=5*pi/30
lash=(.16+.25*tan(pi/9))/81
for load in (23.78,25.33):
    free=w*.027+load*.027**2/(2*J)+lash
    kinetic=J*w*w/2+load*free
    speed=sqrt(2*kinetic/J)
    tc=J*(speed-w)/load
    print('load, deg before contact, shaft Nm for rest at 150ms',load,degrees(free),(load+J*speed/(.15-tc))/8.1)
    for availability in [1,.8,.6]:
        T=4*8.1*availability
        r=next(t for t in rows('stop') if abs(float(t['J'])-J)<1e-8 and t['rpm']=='5' and float(t['drive'])==load
               and t['delay']=='0.027' and float(t['shaft_factor'])==availability)
        if T<=load:
            assert r['angle_deg']=='unbounded'
            continue
        arc=kinetic/(T-load)
        time=tc+J*speed/(T-load)
        rpm=max(0,speed-(T-load)*(.15-tc)/J)*30/pi
        same(r,angle_deg=degrees(arc+free),event_J=arc*T,time_s=time)
        print('fraction, deg, s, yaw rpm at 150ms, shaft J proxy',availability,degrees(arc+free),time,rpm,arc*T/.9)

# Corner-plane extrema at a rectangular footprint for all stations or one absent.
x=71*62/hypot(62,116)
y=71*116/hypot(62,116)
for r in rows('impact'):
    u=float(r['gap'])+float(r['stroke'])
    N,M,R=(310,91,359) if r['reaction']=='extra' else (242,69.32,280)
    # Gaps in mm. Four surviving corners allow pure shift or tilt about one axis.
    # Three allow both maximum slopes together with the maximum center shift.
    if r['lost']=='-1': work=max(u*N/1000,M*asin(u/x))
    else: work=u*N/1000+M*asin(hypot(u/x,u/y))
    work+=R*.00170
    force=2000*work/float(r['stroke'])
    same(r,F_N=force,work_J=work,single_M6_MPa=force/20.1)
    if r['lost'] in ('-1','0') and r['reaction']=='extra' and r['width']=='10' and r['gap']=='0.35':
        print('lost, stroke mm, linear peak kN, M6 nominal MPa',r['lost'],r['stroke'],force/1000,force/20.1)
print('thermal closure K, seat/pilot/adverse keeper',.020/(80*12e-6),.022/(60*12e-6),
      (.35-.15-76*tan(radians(.1)))/(90*23e-6))
print('coil W at 24V nominal resistance and -8% resistance',24**2/46.45,24**2/(.92*46.45))
