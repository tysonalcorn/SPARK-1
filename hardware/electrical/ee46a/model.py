"""Reconcile original frozen review inputs. Arithmetic only."""
import sys,math,csv,zipfile,itertools
from pathlib import Path
from collections import defaultdict
o=Path(sys.argv[1])
g,s,e=[zipfile.ZipFile(n)for n in sys.argv[2:5]]
G='studies/g45/results/';E='hardware/electrical/ee46/'
def csvread(z,k):return list(csv.DictReader(z.read(k+'.csv').decode().splitlines()))
def out(k,a):
 with (o/(k+'.csv')).open('w',newline='')as f:
    w=csv.DictWriter(f,list(a[0])+['release'],lineterminator='\n');w.writeheader()
    for r in a:w.writerow({k:round(v,7)if isinstance(v,float)else v for k,v in r.items()}|{'release':0})
def f(r,k):return float(r[k])
ref=csvread(g,G+'balance')
s45=csvread(s,'snap/cases')
def idx(r):return r['pose'],round(f(r,'wheel')),round(f(r,'bay'))
new={idx(q):q for q in csvread(e,E+'tables/updated_mass')if q['head']=='schedule'}
l22={q['pose']:q for q in s45 if q['pack']=='B60'and q['level']=='mid'and q['model']=='FOUR'and q['load']=='task'}
l23={q['pose']:q for q in csvread(s,'snap/l23-integration')if q['pack']=='B60'and q['level']=='mid'and q['model']=='FOUR'and q['load']=='task'and q['band']=='schedule'}
rows=[];contacts=[]
for r in ref:
 key=idx(r);k,w,b=key
 if key not in new:continue
 old,alt=l22[k],l23[k]
 inc=f(alt,'kg')-f(old,'kg')
 t=f(r,'total')+inc
 L=f(new[key],'kg')
 xyz=[(f(r,'total')*f(r,ax.upper())+f(alt,'kg')*f(alt,ax)-f(old,'kg')*f(old,ax))/t for ax in 'xyz']
 rows.append(dict(pose=k,wheel_each=w,bay=b,G45_L22_N40=f(r,'total'),schedule_delta=inc,G45_L23_N40=t,
    x=xyz[0],y=xyz[1],z=xyz[2],EE46_L23_H20=L,H20_x=f(new[key],'x'),H20_y=f(new[key],'y'),H20_z=f(new[key],'z'),
    total_delta=L-t,pack_only_delta=5.8-11.1,other_delta=(L-t)+5.3,remaining_if_N10=b-2.8,remaining_if_H20=b-5.8))
 if w!=5 or b!=20:continue
 for tag,m,(x,y,z) in [('N40',t,xyz),('H20',L,[f(new[key],ax)for ax in 'xyz'])]:
  for grade,load,a,d in itertools.product([0,.01],[0,22.2],[-1,1],[-1,1]):
   u=(x+13+a*(grade*z+load*1016/(9.80665*m)))/189
   v=y/236
   q=(1+a*u)*(1+d*v)/4
   for kind,F in [('bilinear',q),('times1.5',q*1.5),('fraction70',.70)]:
    n=m*9.80665*F
    for drag in [.25,1]:
     tau=1.5*(n*math.sqrt(2*.0675*.00635-.00635**2)+drag*.055*.0675*m*9.80665)
     contacts.append(dict(pack=tag,pose=k,grade=grade,contact_N=load,sx=a,sy=d,model=kind,normal=n,drag=drag,
      torque_Nm=tau,margin_at23_6=23.6-tau,required_mu=tau/n/.0675,loss_signed_mm=-(a*u+d*v)/math.hypot(1/189,1/236)))
out('substitution',rows);out('loads',contacts)
for k in ['H20','N40']:
 for mode in ['times1.5','fraction70']:
  a=[x for x in contacts if x['model']==mode and x['pose']=='park'and x['pack']==k and x['grade']==0 and x['contact_N']==0]
  print(k,mode,[round(max(v['torque_Nm']for v in a if v['drag']==d),4)for d in [.25,1]],round(min(t['loss_signed_mm']for t in a),3))
print('base',next(v for v in rows if v['pose']=='park'and v['wheel_each']==5 and v['bay']==20))
duty=csvread(e,E+'tables/updated_duty')
runs=csvread(e,E+'tables/legs')
r0={(x['profile'],x['route'],x['legs'],x['leg']):x for x in runs}
storage=[('N10',480,2.8,5,10),('N20',960,5.3,10,20),('H20',1040,5.8,10,20),('GC2',1536,15.6,45,100)]
body=[];d=[]
for x in duty:
 if x['yaw']!='future':continue
 h=f(x,'h');u=f(x,'plus3_Wh');t=f(x,'drive_plus3_Wh')
 z=r0[(x['profile']+'-future',x['route'],x['legs'],x['leg'])]
 meta=dict(profile=x['profile'],route=x['route'],legs=x['legs'],leg=x['leg'],h=h,upper=u,traction=t)
 body.append(dict(**meta,H20=u<=624,N40=u<=1152,H20_margin=624-u,N40_margin=1152-u))
 for name,wh,m,cont,mx in storage:
  p=f(z,'Dpeak')+3/42
  d.append(dict(**meta,island=name,drive_kg=m,delivery_Wh=wh*.6,margin=wh*.6-t,margin_at65=wh*.52-t,
    average_limit_W=wh*.6/h,peak_42V_example=p,margin_rated_A=cont-p,margin_max_A=mx-p,
    four_rated_gap_W=(42*mx-(2800/.85+50)),installed=0))
out('upper',body);out('traction',d)
stand=[]
for x in csvread(g,G+'exchange'):
 if x['rooms']!='8'or x['upper']!='52-20':continue
 h=f(x,'h_leg');u=f(x,'upper_required')+3*h
 stand.append(dict(profile=x['mode'],yaw=x['hold'],minutes=h*60,three_legs_min=3*h*60,three_plus_service=3*h*60+40,
  upper=u,H20_margin=624-u,nominal_drive_115_plus3=118*h,N10_margin=288-118*h,N20_margin=576-118*h))
out('standalone',stand)
for r in stand:print(r)
