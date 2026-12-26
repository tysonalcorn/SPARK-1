"""Conservative swept projection to fixed chassis and independent eye corner replay."""
from carrier import *
V=unpack('raised-clearance');D=unpack('carrier')
L={i['id']:i['group'] for i in rows('ledger')}
M={i['id']:i['mode']for i in rows('carrier-mass')}
B={k:q for k,q in V.items()if (L.get(k)=='L24'and bb(q)[5]>=980.5999) or k=='roof'}
p=(137,0,1054.7)
eye={k:q for k,q in B.items()if k.startswith(('H9_GV_','H9_IR_')) and not k.startswith(('H9_GV_EL_','H9_GV_AZ_','H9_GV_elevation_frame','H9_IR_lip','H9_IR_cheek_bar'))}
guard={k:q for k,q in B.items()if k.startswith(('H9_IR_lip','H9_GL_'))}
P=[]
for yaw,tilt in product([-10,0,10],repeat=2):
 T={j:s.rotate(p,(137,1,1054.7),-tilt).rotate(p,(137,0,1055.7),yaw)for j,s in eye.items()}
 for k,q in guard.items():audit(P,str((yaw,tilt)),k,q,T)
save('eye',P)
print(len(eye),len(guard),sum(t['blocks']for t in P))
G=[]
for k,q in B.items():
 if k.startswith('mount_M4'):continue
 x,y,z,X,Y,Z=bb(q)
 # loose rectangular prism, refine any near rounding via mesh
 r=math.hypot(max(abs(x),abs(X)),max(abs(y),abs(Y)))
 method='AABB'
 if r>196:
    pts,_=q.tessellate(.05,.068)
    r=max(math.hypot(t.x,t.y) for t in pts)+.5
    method='triangulated+0.5'
 if k in eye or k.startswith(('H9_GV_EL_','H9_GV_elevation_frame')):
    r=137+math.sqrt(max(abs(x-137),abs(X-137))**2+max(abs(y),abs(Y))**2+max(abs(z-1054.7),abs(Z-1054.7))**2)
    method='gaze sphere'
 G.append(dict(id=k,r=r,low=z,top=Z,method=method,release=0))
save('turning',G)
# For each stationary item find only the movable radii in its actual Z band.
A=[]
for k,q in V.items():
 if k in B or k in D:continue
 x,y,z,X,Y,Z=bb(q)
 r=math.hypot(max(x,-X,0),max(y,-Y,0))
 if Z<975:continue
 band=[i for i in G if i['low']<Z and i['top']>z]
 m=max(band,key=lambda i:i['r'])if band else None
 A.append(dict(id=k,radial_floor=r,max_z=Z,near=len(band),largest=m['id']if m else '',clear_bound=r-m['r']if m else '',release=0))
save('chassis-turn',A)
print('radius',max(q['r']for q in G),'min meet',min(i['clear_bound']for i in A if i['near']))
print('internal',min(r['low'] for r in G),max(bb(q)[5] for k,q in D.items() if M[k]=='fixed'))
# Feed comparison, contact path and clearance after the core change
F=[]
for a in [0,180,90,270]:
 p=cq.Workplane('YZ').moveTo(0,864.2).lineTo(0,970).radiusArc((54,1024),54).lineTo(67,1024).wire().val()
 t=cq.Workplane('XY',origin=(0,0,864.2)).circle(4.7).sweep(p).val()
 audit(F,'bend',str(a),rz(t,a),V)
 if a in (0,180):
    for d in (0,40,60,75):
        audit(F,'pull',str((a,d)),rz(box(-7.9,7.9,66,97.5+d,1016.15,1031.85),a),V)
for d in [19.7,22,23,26]:audit(F,'feed',str(d),cz(0,0,824,1010,d/2),V)
save('cable',F)
