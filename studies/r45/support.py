"""Independent virtual S41 reactions, restraint and assembly tests. Keep all alternatives separate."""
from peers import *
import math
p=group([r['id']for r in tr('tower')],data('results/tower.zip'))
w={r['id']:float(r['density_g_cm3'])*1e-6 for r in rows(data('results/parts.csv','s39')) if r['solid_g']!='unknown'}
g=9.80665
weight=[['section','gauge_kg','mass_kg','cx','cy','cz','eccentric_100N_single_loss_N','whole_X_row_loss_Nm','whole_Y_row_loss_Nm','zero_friction_credit','release']]
for section,a,b,z0 in [('plate',130,130,175.3),('post',62,125,208)]:
 for dummy in (0,2):
  idx=[r['id']for r in tr('tower')if r['id'] in w and (section!='post' or r['group']!='base')]
  sums=sum((w[k]*p[k].Volume()*np.array([1,*p[k].Center().toTuple()])for k in idx),dummy*np.array([1.,-19.5,5,482]))
  m=sums[0]
  cx,cy,cz=sums[1:]/m
  H=865-z0
  P=m*g
  vals=[]
  # Closed-form opposite and same-row reactions, worst over all pull directions.
  for i,j in product([-1,1],repeat=2):
   expected=next(r for r in tr('external')if r['plane']==section and int(r['dummy_kg'])==dummy and list(map(float,r['lost'].split()))==[i*a,j*b])
   worst=max(0,.5*(P*(i*cx/a+j*cy/b)+100*H*np.hypot(1/a,1/b)),.5*(100*H/a-P*(1+i*cx/a)),.5*(100*H/b-P*(1+j*cy/b)))
   assert abs(worst-float(expected['tension_N']))<=.00051
   vals.append(worst)
  X=(100*H+P*(a+abs(cx)))/1000
  Y=(100*H+P*(b+abs(cy)))/1000
  print(section,dummy,'kg',m,'CoG',cx,cy,cz,'peak',max(vals),'remaining line moment if opposite row lost',X,Y)
  if section=='plate':
   print('free tip N about square foot edge',P*(150-max(abs(cx),abs(cy)))/H)
  weight.append([section,dummy,*[round(v,6)for v in (m,cx,cy,cz,max(vals),X,Y)],1,0])
save('support',weight)
# S41 seats and G41 lower stops are sensitive to small angular errors.
s=Path('inputs/peers')
G=group([r['id'] for r in rows((s/'Cradle.csv').read_bytes())],(s/'Cradle.zip').read_bytes())
blocks={k:v for k,v in G.items() if k.startswith('shear_')}
test=[['yaw_deg','dx_mm','dy_mm','collision_sites','sum_overlap_mm3','residual_bolt_radial_mm','release']]
for th,x,y in [(0,0,0),(0,.065,0),(0,.075,0),(.025,.05,0),(.04,0,0),(.05,0,0),(.075,0,0)]:
 v=p['bench_plate'].rotate((0,0,0),(0,0,1),th).translate((x,y,0))
 touching=check('',{'plate':v},blocks)
 margin=.25-max(math.hypot(x+i*130*(math.cos(math.radians(th))-1)-j*130*math.sin(math.radians(th)),y+i*130*math.sin(math.radians(th))+j*130*(math.cos(math.radians(th))-1))for i,j in product((-1,1),repeat=2))
 print('stop limits',th,x,y,len(touching),sum(touching.values()),'straight M10 margin',margin)
 test.append([th,x,y,len(touching),round(sum(touching.values()),6),round(margin,6),0])
save('lower-fit',test)
# S41 optional port centers transferred to G41 host analytically, only a virtual subtractive study.
tp=G['T_interface']
before=tp.Volume()
probes={}
for i,j in product([-1,1],repeat=2):
 x,y=62*i,125*j
 v=cyl(x,y,160,178,12)
 assert abs(common(tp,v)-math.pi*36*12.7)<.001
 tp=tp.cut(v)
 probes[i,j]=v
print('four unobstructed Ø12 volumes',before-tp.Volume(), 'host after hypothetical subtraction',tp.isValid(),len(tp.Solids()))
assert len(tp.Solids())==1 and tp.isValid()
sp=({v:q for v,q in G.items()if v!='T_interface'})
print('nearest other G41 body to proposed port mm',min(min((q.distance(v),n)for n,q in sp.items()) for v in probes.values()))
assert not check('modified G41 vs 95',{'hybrid':tp},sp)
combo=p|G|{'T_interface':tp}
for i,j in probes:
 x,y=i*62,j*125
 others={k:b for k,b in combo.items()if k!='floor_M5_%d_%d'%(i,j)}
 tools={'bit':cyl(x,y,115,177,6),'head':cyl(x,y,70,182,8.5),'shaft':cyl(x,y,75,222,5)}
 assert not check('hybrid access',tools,others)
print('Hypothetical geometry only. No fixture release, bolt capture, hand access or structural credit.')
