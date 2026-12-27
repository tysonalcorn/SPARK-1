# SPDX-License-Identifier: MIT
"""Independent S66 bounds. No physical door, fixture or safety qualification."""
import math as M,csv,sys
from pathlib import Path
p=Path(sys.argv[1])
def rows(name):
    with (p/(name+'.csv')).open(encoding='utf-8-sig')as f:
        return list(csv.DictReader(f))
def ck(x,y):
    assert abs(x-float(y))<1e-5,(x,y)
def cis(a):
    t=M.radians(a)
    return complex(M.cos(t),M.sin(t))
# Wrist resultant with 1.5 factor. Find small-angle threshold by solving a*cos + b*sin.
coef={}
for q in rows('compact_pitch'):
    A=1.5*(float(q['neutral_gravity_Nm'])+.104*float(q['vertical_N']))
    B=.156*float(q['horizontal_N'])
    C=1.5*float(q['inertial_Nm'])
    v=cis(float(q['pitch_down_deg']))
    ck(A*v.real+B*v.imag+C,q['absolute_demand_Nm'])
    if q['variant']=='lever' and q['vertical_N']=='22.2' and q['horizontal_N']=='22.2':coef[int(q['pitch_down_deg'])]=(A,B,C)
a,b,c=coef[0]
angle=M.degrees(M.atan2(b,a)-M.acos((5-c)/M.hypot(a,b)))
print('Lever 22.2 N each. Margin at 3 degrees %.6f Nm, crosses 5 Nm at %.4f degrees'%(5-c-a*cis(3).real-b*cis(3).imag,angle))
# Hand-off while stationary. A 400 mm effective gap and a 560 mm gap are different trials.
forces={0:[],80:[]}
for q in rows('offset'):
    offset=int(q['offset_mm'])
    r=float(q['inner_r_mm'])
    M0=float(q['door_Nm'])*1000
    F=M0/r
    ck(F,q['inner_N'])
    ck(F*offset/1000,q['fork_Nm'])
    forces[offset].append(F)
assert len(forces[0])==len(forces[80])==40 and min(forces[0])>40>max(forces[80])
print('Stationary force maxima %.4f N and %.4f N. Shifted narrow lever can lose only %.3f mm radius before 40 N'%(max(forces[0]),max(forces[80]),407-15251.4/40))
clashes={int(t['side']):int(t['positive']) for t in rows('seat') if t['mode']=='offset' and t['state']=='fold'}
assert sorted(clashes.values())==[2,24]
print('Separate folded host positive pairs',clashes)
# Reconstruct T01 world points using complex multiplication and test moment equilibrium.
tr=rows('second')
def loc(q,axis):
    front=axis=='F'
    root=complex(float(q['X']),float(q['Y'])-417.4)+cis(float(q['heading']))*(313 if front else -247)
    u=cis(float(q['heading'])+float(q[axis+'_angle']))
    return root,u,root+u*float(q[axis+'_len'])
for i,q in enumerate(tr):
    assert int(q['n'])==i
    if 214<=i<=956:
        torque=687*float(q['H_N']) if i<233 else 0
        for axis in 'AF':
            F=float(q[axis+'_N'])
            if not F:continue
            contact=loc(q,axis)[2]/cis(float(q['t']))
            ck(contact.real,-42)
            torque-=F*contact.imag
        ck(torque,15251.4)
assert len(tr)==1607
# Exact circular segment in 23.6 mm axial width instead of a CAD Boolean.
q=tr[957]
ck(float(q['sec'])-float(tr[956]['sec']),.010)
point=loc(q,'A')[2]/cis(float(q['t']))
dist=abs(point.real)-22
assert 16<dist<20 and -812<point.imag<-20
volume=23.6*(400*M.acos(dist/20)-dist*M.sqrt(400-dist**2))
ck(volume,rows('second_hits')[0]['common_mm3'])
print('T01 last-contact return geometric overlap after 10 ms %.6f mm3'%volume)
# Unpowered retreat. The near intersection with the swept outer radius gives the
# worst clearance exactly if alignment with the leading corner occurs during return.
r=tr[956]
root,u,point=loc(r,'A')
along=-(root/u).real
lateral=(root/u).imag
outer=M.hypot(832,22)+20
length=along-M.sqrt(outer**2-lateral**2)
critical=root+length*u
d=critical/(832-22j)  # leading corner at full opening in world XY
time=-M.degrees(M.atan2(d.imag,d.real))/15.6
travel=float(r['A_len'])-length
assert 0<time<1 and 245<length<float(r['A_len'])
trace=rows('yield_trace')
m=max(float(r['retreat_mm'])for r in trace)
assert 0<=travel-m<.001
print('Frozen boom direction, continuous maximum passive retreat %.6f mm at %.6f s. 1 ms samples %.6f mm'%(travel,time,m))
print('Beyond 100 mm/s active retreat, minimum extra give sampled %.4f mm. Zero resistance and no physical release assumed'%max(float(r['retreat_mm'])-100*float(r['sec']) for r in trace))
# Complete lever contact study, excluding shifted forks and unknown items.
t=[r for r in rows('new_lots') if r['branch']!='bar']
mass=sum(float(r['total_kg']) for r in rows('new_parts') if r['branch']!='bar')
lo,hi=[90*sum(float(r['lot_h_'+k])for r in t if r['basis']=='shop')for k in ['min','max']]
ck(mass,rows('estimate')[0]['kg'])
print('Original contact set %.6f kg, machining proxy USD %.2f to %.2f, prior parts %.2f, open %d'%(mass,lo,hi,sum(float(r['USD_min'])for r in t if r['basis']=='prior'),sum(r['basis']=='open'for r in t)))
