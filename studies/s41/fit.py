"""Axis and insertion envelopes. No precision or ratings are attributed to unknown drawing features."""
from tower import *
def volume(v,w):return round(sum(i.Volume()for i in v.intersect(w).Solids()),7)
rows=[]
A=envelope()
for d in [10.00,10.29,10.50,10.65,10.8,10.90,11,11.50]:
    M,N=setpair(d)
    v=rotfloor(M)
    feed=cyl(0,d,3,28,9.32)
    rows.append(dict(axis=d,tab_to_nut_mm=round(A.distance(N),6),tab_hit_mm3=volume(A,N),entry_hit_mm3=volume(feed,v),head_path_margin=round(d-4.66-5.63,4),wide_margin=round(d-4.75-5.75,4),slot_travel_left_mm=round(1-abs(d-10.5),4),release=0))
save('axis',rows)
print(rows[3],rows[6])
# Local idealised 45 degree flank. Axis Y, face z0 and core z=-6.34.
# At z=-4.5 the X envelope is 10-4.5-1.5/sqrt(2).
shaft=[]
for depth,drift,width,web,square in product([1.5,1.6],[0,.05,.1],[9,9.1],[1.50,1.60],[0,.10,.25,.40]):
    need=width/2+drift-(10-depth-3-web/math.sqrt(2))
    residual=square-need
    shaft.append(dict(lip=depth,x_offset=drift,nut_width=width,diagonal_web=web,assumed_chamfer_legs=square,horizontal_margin_mm=round(residual,6),actual_size_known='no',release=0))
save('flanks',shaft)
# Bracket and panel independent bolt centering. End slide nut aligned with bolt.
s=[]
for kind,a,L,seat,lever in [('bracket',2.65,8,3,3),('tab',2.8,30,24.5,24.5)]:
    for off,deg,lip,dL,ds in product([0,.05,.1,.12],[0,.25,.5],[1.5,1.65],[-.20,0,.20],[-.10,.10]):
        bias=off+lever*math.tan(math.radians(deg))
        tip=L+dL-seat-ds
        s.append(dict(type=kind,bias_mm=off,tilt_deg=deg,lip=lip,d_length=dL,d_grip=ds,radial_mm=round(min(a-2.5,.13)-bias,5),reach_past_nut_mm=round(tip-lip-3,5),nominal_floor_mm=round(6.34-tip,5),release=0))
save('bolt-stack',s)
# Aligned hole screen for M10. Deliberately offset in X. No table clamping load or shear capacity inferred.
p=readin(D/'tower.csv',D/'tower.zip')
t=[]
for i,j in product((-1,1),repeat=2):
    for dx in [-.26,-.24,0,.24,.26]:
        a=p[f'T_{i}_{j}_bolt'].translate((dx,0,0))
        t.append(dict(x=i*130,y=j*130,dx=dx,plate_mm3=volume(a,p['bench_plate']),host_mm3=volume(a,p['T_interface']),release=0))
save('table-stack',t)
# Cases for the actual M3 pull and post tab assembly.
e=[]
for tag in ('U0_rear_L_0','U1_rear_R_0'):
    tap=p['tab_'+tag]
    nut=p['T9_'+tag+'_clip']
    grip=p['T9_'+tag+'_M3']
    x,y,z=(bb(tap)[:3]+bb(tap)[3:])/2
    i,j=int(np.sign(x)),int(np.sign(y))
    for off,phi,dx in [(.0,0,0),(.05,.5,0),(.05,.5,-.01),(.1,.5,0),(.10,.50,-.10),(.20,0,-.20)]:
        # x rotation displacement repaired by letting each bolt recenter inside its hole
        for sign in [-1,1]:
            mtag=tag+'_'+str(sign*9)
            hole_move=off+sign*9.5*math.sin(math.radians(phi))
            q=tap.rotate((x,y,z),(x,y+1,z),phi).translate((off,0,0))
            nominal=p['spacer_M5_'+mtag]
            # positive shift is in world X. At a centered slot, do not apply hole error to the screw.
            for shift,mode in [(hole_move+dx,'follow'),(0,'center')]:
                v=nominal.translate((shift,0,0))
                post=p[f'post{i}_{j}']
                e.append(dict(station=tag,bolt=sign,offset=off,roll=phi,relative_dx=dx,method=mode,position=round(shift,7),bolt_to_tab_mm3=volume(v,q),bolt_to_post_mm3=volume(v,post),release=0))
save('seat-centering',e)
print('differential centering',len(e),sum(v['bolt_to_tab_mm3']>0 for v in e),sum(v['bolt_to_post_mm3']>0 for v in e))

