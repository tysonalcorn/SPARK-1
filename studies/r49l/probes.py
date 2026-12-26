from common import *
import tempfile
v=asm('joint')
print('Material rows',len(z.namelist()),len([n for n in z.namelist() if n.endswith('.csv')]),sum(len(table(n[:-4])) for n in z.namelist()if n.endswith('.csv')))
with tempfile.TemporaryDirectory()as f:
 for stem,n in [('shield',28),('core24',24),('route24',18)]:
  file=Path(f)/(stem+'.step')
  file.write_bytes(z.read(file.name))
  D=cq.importers.importStep(str(file)).solids().vals()
  print(stem,len(D))
  assert len(D)==n
for entry,key in zip(table('track'),['crown','outer_clamp','outer_clamp','inner_clamp']):
 def cylinder(d):return cq.Solid.makeCylinder(float(entry[d])/2,float(entry['Z'])-float(entry['z']),(0,0,float(entry['z'])))
 void=amount(cylinder('OD').cut(cylinder('ID')).cut(v[key]))
 print('Missing mm3',entry['label'],void)
 assert void<.0001
b=index(v)
out=[]
for dz,d in [(0,.98),(0,1.6),(.45,1.43),(.45,1.6),(.59,1.6),(.61,1.6),(.65,1.6)]:
 # Center line, supplement z samples in source. Shift the inner clamp / crown as a unit.
 zc=980.2+dz/2
 case=b|index({k:v[k].translate((0,0,dz))for k in ['crown','inner_clamp']})
 for angle in [0,30,90,180]:
  q=cq.Solid.makeCylinder(d/2,372.5,(37.5,0,zc),(1,0,0)).rotate((0,0,0),(0,0,1),angle)
  hit=hits(q,case)
  target=dict(hit).get('inner_clamp',0)
  obs=[k for k,val in hit if k!='inner_clamp']
  out.append([dz,d,zc,angle,target,len(obs),' '.join(obs)])
 print('Rise / dia / aim Z',dz,d,zc,'target mm3, other hits',[(line[4],line[-1])for line in out[-4:]])
with open('probes.csv','w',newline='')as f:
 w=csv.writer(f,lineterminator='\n'); w.writerow(['rise','diameter','aim_z','heading','target_mm3','obstructions','other']);w.writerows(out)
# Full strips for the two lower M5 screw approaches, pickup and seat
scope={r['id']:r['scope']for r in table('mass')}
low={k:entry for k,entry in b.items()if scope.get(k)in(None,'body posts','workholding')or k.startswith(('J24_boss','stay_M5','foot_M4','spacer_','bench_M6','saddle_M3','cable_'))or k in ('Y_plate','T_plate','fork')}
print('Vehicle stripped solids',len(low))
for bolt,(q,(x,y,h,X,Y,H)) in low.items():
 if '-U24_neck' not in bolt or abs(abs((x+X)/2)-72)>.1:continue
 x=(x+X)/2;y=(y+Y)/2
 for dx,dy in [(53,0),(-53,0),(0,-58)]:
  for t in [899,905]:
   for radius,lo,hi in [(4.8,t-H+h-.25,t),(5.1,t,t+6)]:
    gauge=cq.Solid.makeBox(2*radius+abs(dx),2*radius+abs(dy),hi-lo,(x+min(0,dx)-radius,y+min(0,dy)-radius,lo))
    print('screw',bolt,dx,dy,t,radius,hits(gauge,low,[bolt]))
 print('seat',bolt,hits(cq.Solid.makeCylinder(4.8,37.5,(x,y,871.5)),low,[bolt]))

