"""Independent geometry checks in the two detached configurations. No load rating."""
from model import *
def readm(n):return readin(D/(n+'.csv'),D/(n+'.zip'))
def overlap(a,b):return sum(abs(v.Volume())for v in a.intersect(b).Solids())
a,b=readm('corner'),readm('local')
m=a['sample230'].rotate((0,0,0),(1,1,1),120).translate((-52,125,590))
def diff(u,v):return sum(abs(w.Volume())for w in u.cut(v).Solids())
print('residuals',diff(m,b['sample230']),diff(b['sample230'],m))
assert max(diff(m,b['sample230']),diff(b['sample230'],m))<1e-4
rows=[]
for tag,d,up in [('corner',a,0),('seat',b,1)]:
    for name in ['sample230','second230'][:2 if tag=='corner'else 1]:
        # Positive in-plane edge distance, lowering only as overlap witness.
        t=d['worktop'];u=d[name];L=bb(u);B=bb(t)
        edge=min(min(L[n]-B[n],B[n+3]-L[n+3]) for n in range(3) if n!=up)
        delta=[0,0,0];delta[up]=-.05
        rows.append(dict(view=tag,member=name,normal_gap=round(L[up]-B[up+3],6),edge_min_mm=round(edge,5),area_witness_mm2=round(overlap(t,u.translate(tuple(delta)))/.05,5),release=0))
        assert edge>0 and rows[-1]['normal_gap']==0
save('table-footprint',rows)
rows=[]
for v in read(src/'bolt-stack.csv'):
    if v['type']!='bracket':continue
    phi=math.radians(float(v['tilt_deg']))
    depth=3+float(v['lip'])+float(v['d_grip'])
    margin=2.63-2.5/math.cos(phi)-depth*math.tan(phi)-float(v['bias_mm'])
    rows.append(dict(**v,far_lip_margin_mm=round(margin,8),bind=int(margin<0)))
assert sum(r['bind']for r in rows)==36 and len(rows)==144
save('full-lip',rows)
rows=[]
for tag in ['a','b']:
    for tilt,dx in product((0,.25,.5,.75),[.05,.1,.12]):
        s=a['a_M5'].rotate((0,0,3),(0,1,3),-tilt).translate((dx,0,0))
        v=overlap(s if tag=='a'else rotfloor(s),a['sample230'if tag=='a'else 'second230'])
        phi=math.radians(tilt)
        rows.append(dict(leg=tag,tilt_deg=tilt,offset_mm=dx,depth_mm=4.50,min_radial=round(2.63-2.5/math.cos(phi)-4.5*math.tan(phi)-dx,7),interference_mm3=round(v,10),release=0))
save('corner-bias',rows)
assert all(r['interference_mm3']>.001 for r in rows if r['tilt_deg']==.5 and r['offset_mm']==.1)
rows=[]
for t in ['dog','stem']:
    rad=9.905 if t=='dog'else 9.9
    for angle,shift,loss in product((0,.1,.2,.3),[0,.05,.1],[0,.05]):
        a=math.radians(angle)
        gap=10-loss-shift-19*math.tan(a)-rad/math.cos(a)
        rows.append(dict(member=t,axis_error=shift,tilt_deg=angle,radial_hole_loss_mm=loss,bottom_margin_mm=round(gap,8),closed=int(gap<=1e-8),release=0))
save('grid-tilt',rows)
print('full lip, sample and tool checks done')

