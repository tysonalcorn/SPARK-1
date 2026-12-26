"""Envelope checks for rolled tab pairs, retained screw travel and head interface. No manufacturing authority."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'s39'))
from core import *
src=Path('../s39/results')
p=readin(src/'parts.csv',src/'Fixture39.zip')
rows=read(src/'stations.csv')
def cm(v,q):return sum(i.Volume() for i in v.intersect(q).Solids())
t=[];s=[]
for r in rows:
    x,y,z=map(float,[r['x'],r['y'],r['z']])
    i,j=int(x/62),int(y/135)
    tag=r['id'][4:]
    bolt=p['T9_'+tag+'_M3']
    clip=p['T9_'+tag+'_clip']
    post=p[f'post{i}_{j}']
    for dy in [4.20,4.25,4.55,4.58]:
        v=bolt.translate((0,dy*j,0))
        overlap=cm(v,clip)
        assert (overlap>1e-6)==(dy>4.57)
        t.append(dict(station=tag,retract=dy,major_clear_mm=round(157.94+dy-161.70,3),axial_mm=round(166.01-161.44-dy,3),nearest_mm=round(v.distance(clip),5),overlap_mm3=round(overlap,6),release=0))
    for delta,deg in [(0,.7),(0,.8),(.05,.4),(.05,.5)]:
        for sign in (-1,1):
            bolt=p['spacer_M5_'+tag+'_'+str(sign*9)]
            v=bolt.rotate((x,y,z),(x,y+1,z),deg).translate((delta,0,0))
            shift=abs(delta+9.5*sign*math.sin(math.radians(deg)))
            over=cm(v,post)
            s.append(dict(station=tag,sign=sign,X_bias_mm=delta,turn_deg=deg,computed_shift_mm=round(shift,7),post_mm3=round(over,7),bind=int(over>1e-6),release=0))
save('clip',t);save('post-angle',s)
for d in sorted(set(a['turn_deg'] for a in s)):print('turn',d,sum(v['bind'] for v in s if v['turn_deg']==d))
print(t[:4])
# Count actual core material hit by L17 nominal major envelopes. Neither interface is installed.
q=[]
for i,j in product([-1,1],repeat=2):
    for kind,k,u in [('L17_post',f'post{i}_{j}',cyl(62*i,125*j,847,865,5)),('L17_rib',f'rib_{i}_855',cyl(62*i,78*j,844,866,6.8))]:
        q.append(dict(reference=kind,stand=k,major_or_clearance_overlap_mm3=round(cm(p[k],u),5),release=0))
save('unmodified',q)
print(q[:2])
# On the separate vehicle, check the two major-bore axes against each other, without using installed screw length.
b=[]
for j in [-1,1]:
    for off in [18,16]:
        for d,D1 in [(4,3),(3.3,2.5)]:
            v=rod((169,j*off,225),(1,0,0),d,10)
            thread=cyl(167+8*j,21*j,215.5,229.5,D1)
            vert=cyl(167,21*j,215.5,229.5,4)
            b.append(dict(horizontal_axis_y=j*off,cylinder_d=d,tap_envelope=D1,majorOverlap_mm3=round(cm(v,thread),6),to_other_bore_mm=round(v.distance(vert),6),axis_section_gap_mm=round(21-off-(d+D1)/2,5) if j==1 else 'different X',release=0))
save('separate-saddle',b)
print(b[4:])

