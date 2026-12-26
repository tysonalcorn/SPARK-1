"""Independent L28 checks. Run from report with CadQuery 2.7. Offline only."""
from pathlib import Path
import csv,math
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
p=Path('../L28')
def rows(n):return list(csv.DictReader((p/(n+'.csv')).open()))
kit=Path(__file__).resolve().parent
def assembly(n):
 with (kit/'parts.csv').open() as f:
  all_ids=[i for i in csv.DictReader(f) if i['assembly']==n]
 included=[i for i in all_ids if i['proof_index']!='']
 parts=cq.Shape.importBrep(str(kit/(n+'.brep'))).Solids()
 assert [int(i['source_index'])for i in all_ids]==list(range(len(all_ids)))
 assert [int(i['proof_index'])for i in included]==list(range(len(parts)))
 assert len(set(i['id']for i in all_ids))==len(all_ids)
 assert all(t.isValid()for t in parts)
 print(n,len(all_ids)) # original assembly count, including untested components
 return dict(zip([i['id']for i in included],parts,strict=True))
def bb(t):
 b=t.BoundingBox()
 return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def overlap(a,b):
 if min(min(a[i+3],b[i+3])-max(a[i],b[i]) for i in range(3))<=1e-6:return False
 return True
def vol(a,b):
 if not overlap(bb(a),bb(b)):return 0
 return sum(abs(t.Volume())for t in a.intersect(b).Solids())
def rot(t,deg):return t.rotate((0,0,0),(0,0,1),deg)
def cyl(x,y,z,r,n,d=(0,0,1)):return cq.Solid.makeCylinder(r,n,(x,y,z),d)
def fit(a,b):
 return sum(vol(a,t)for t in b)
def lateral(s,d,z):
 return cyl(0,54.1*s,z,d/2,24.9,(0,s,0))
def bench():
 cas=cq.Shape.importBrep(str(kit/'case-lift.brep'))
 print('case valid',cas.isValid())
 for n in ('inert','locked','limited','carrier'):
  m=assembly(n)
  if n=='inert':
   for i in range(6):
    tie=m['tie_'+str(i)];a,b,c,d,e,f=bb(tie)
    x,y=(a+d)/2,(b+e)/2
    base=m['fixed_base'];cap=m['compact_cap']
    assert abs(math.hypot(x,y)-59)<.001 and abs(c-874)<.001 and abs(f-980)<.001
    assert abs(bb(m['pipe_'+str(i)])[5]-968.7)<.001
    if i==0:print('roof lower envelope minus tie head nominal mm',bb(m['roof'])[2]-f)
    bx,by=59*math.cos((2*i+1)*math.pi/6),59*math.sin((2*i+1)*math.pi/6)
    print('tie vs roof, i, 1mm, 4mm axial interference mm3, bit and insertion gauges',i,*[round(vol(tie.translate((0,0,q)),m['roof']),5)for q in (1,4)],*[round(vol(cyl(bx,by,980,r,106),m['roof']),5)for r in (4,5.35)])
  if n=='carrier':
   print('case mass delta g',.0027*(cas.Volume()-m['case'].Volume()))
   for s in (-1,1):
    for b in [m['case'],cas]:
     ann=cyl(0,s*59,873,2.17,10.5).cut(cyl(0,s*59,873,2.06,10.5))
     print('side and equivalent land',s,round(vol(ann,b)*10.5/ann.Volume(),5))
    local=[q for k,q in m.items() if k!='case']+[cas]
    print('raised case nominal d8, z+0.50 and +0.51, d10 at z890.5',s,[round(fit(lateral(s,d,z),local),5)for d,z in [(8,890.5),(8,891),(8,891.01),(10,890.5)]])
  else:
   lip=[t for k,t in m.items()if k.startswith('lip_')]
   a=40 if n=='limited' else 0
   print('axial .8/.81 mm, yaw contact by degrees',a,[round(fit(m['ledge'].translate((0,0,d)),lip),7)for d in (.8,.81)],[round(fit(rot(m['ledge'],a+d),lip),7)for d in (.25,.26,.27,.28,.29,.30)])
bench()

def compare(a,b,tol=1e-7):assert abs(float(a)-float(b))<tol,(a,b)
R=rows('ledger');H=[t for t in R if t['group'] in ('L24','L27 stationary')]
pro=rows('provisions')
m=lambda tab:sum(float(i['kg'])for i in tab)
D=rows('delta')
rem={i['part']for i in D if i['action']=='remove'}
kept=[i for i in H if i['id']not in rem]
assert len(kept)==670 and len(rem)==44
ref=m(R)+m(pro)
def sumv(t): return sum(float(k['kg'])*float(k['z'])for k in t)
for n in ('inert','locked','limited','carrier'):
 A=kept+[i for i in D if i['action']==n]
 gross=ref-m(H)+m(A)
 z=(sumv(R+pro)-sumv(H)+sumv(A))/gross
 tab={i['basis']:i for i in rows('mass') if i['model']==n}
 compare(m(A),tab['head']['kg'])
 compare(gross,tab['reserved']['kg'])
 compare(z,tab['reserved']['z'])
 print(n,'head, gross, cg z, broader power case kg',*(round(t,6)for t in [m(A),gross,z,gross+3.216]))
def yaw(A,w,T,dt,B):
 # spring-free acceleration during lag followed by constant net deceleration
 if B<=T:return math.inf
 speed=w+dt*T/A
 return dt*(w+speed)/2+speed**2/(2*(B-T)/A)
count=[0,0,0]
for i in rows('braking'):
 J,s,t,d,b=(float(i[k])for k in ('inertia','rpm','load','lag_ms','torque'))
 a=yaw(J,s*math.pi/30,t,d/1000,b)
 if math.isinf(a): assert i['travel_deg']=='unbounded';count[0]+=1
 else:
  compare(math.degrees(a),i['travel_deg'])
  count[1+int(math.degrees(a)<10)]+=1
print('unbounded, >=10deg, <10deg',count)
for rpm in [1,3]:
 for b in [9,6.3]:
  lo,hi=0,.2;f=lambda x:math.degrees(yaw(.09,math.pi*rpm/30,4.24,x,b))
  for _ in range(50):
   mid=(lo+hi)*.5
   if f(mid)>10:hi=mid
   else:lo=mid
  print('rpm, torque, arrest boundary ms, travel 30/60ms deg',rpm,b,*[round(q,4) for q in [lo*1e3,f(.03),f(.06)]])
for i in rows('bearing'):
 k=float(i['kg']);z=float(i['Z']);g=k*9.81
 hor=math.hypot(4.5*g,4.5*g);ax=5.5*g
 M=(z-952.5)*hor+70.71*ax
 eq=hor+.44*ax+M/43.75
 compare(eq,i['P0']);compare(27700/float(i['load_factor'])/eq,i['static_factor'])
print('high case kg, tilt, yaw, P0, indentation factor, Dpw for adjusted factor 3',k,M*.001,hor*.07071,eq,27700/3/eq,2*M/(27700/9-hor-.44*ax))
for i in rows('impact'):
 k,ag,h,s=[float(i[n])for n in ['kg','g','gap','sag']]
 P=k*9.81*ag*2*(h+s)/s
 compare(P,i['F_N'])
 compare(P*11.3*6/(20*16),i['stress_MPa_4mm_net'])
for h,s in ((.8,.25),(1.2,.10)):
 F=2*ax*(h+s)/s
 print('axial drop, stroke, peak N, M4 tensile proxy MPa both bolts/one',h,s,F,F*18.3/14/8.78,F*18.3/7/8.78)
for i in rows('transport'):
 free,N=map(float,[i['free_deg'],i['dogs']]);T=float(i['yaw'])
 force=T/(.096*N)
 compare(2*force*(1+math.radians(free)*960),i['model_dynamic_peak_N'])
# Angular acceleration sensitivity in the opposite direction after seating against one pocket wall
for theta in [.25,.50,.52]:
 ang=math.radians(theta)
 force=hor*.07071/.096
 impact=2*force*(1+ang*960)
 print('traversed deg, tangential impact N, pressure MPa',theta,impact,impact/17.4)

body=rows('body')
for axis in 'xyz':
 print(axis,'extrema',min(float(i[axis+'0']) for i in body),max((float(i[axis+'1']),i['id'])for i in body))
print('nonmast maximum Z',max((float(i['z1']),i['id'])for i in body if not any(t in i['id'].lower() for t in ['mast','antenna'])))
