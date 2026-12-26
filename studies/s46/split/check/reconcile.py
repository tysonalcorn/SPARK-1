# SPDX-License-Identifier: MIT
import csv,zipfile,sys,math,hashlib
from pathlib import Path
def read(path):return list(csv.DictReader(open(path)))
def output(path,header,rows):
 with open(path,'w')as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
ledger,G=sys.argv[1:3]
assert hashlib.sha256(Path(G).read_bytes()).hexdigest()=='58b40cb753494d4b8cce69b0f10ccc24ce212d967f26e827e07586203b6ed4b3'
g=zipfile.ZipFile(G)
mass=list(csv.DictReader(g.read('studies/g46/results/rack_mass.csv').decode().splitlines()))
ids={q['cad_id']:q for q in read(Path(ledger)/'joined-ids.csv')}
base=read(Path(ledger)/'joined-summary.csv')
net=[]
def add(label,i,m,x,y,z):
 net.append([label,i,m,x,y,z,m*x,m*y,m*z])
def enter(label,i,r,sign):add(label,i,float(r['kg'])*sign,*[float(r[k])for k in 'xyz'])
for i,r in ids.items():
 if i.startswith('W9_')and(i.endswith(('_sweep','_crown','_heel_flash')) or i[5:]=='flash'):enter('retire',i,r,-1)
assert len(net)==16 and 'W9_L_nose_flash'in ids
for r in read('centres.csv'):
 k=r['id'];rho=2.70 if k.endswith('_rail')else 1.27
 assert abs(float(ids[k]['kg'])-rho*float(r['oldmm3'])*1e-6)<5e-6
 enter('sub_old',k,ids[k],-1)
 add('sub_new',k,float(r['mm3'])*rho*1e-6,*[float(r[j]) for j in 'xyz'])
for r in mass:
 if '_cover'not in r['id']:enter('rack',r['id'],r,1)
p=sum(t[2]for t in net if t[0]=='rack')
add('reserve','traction',-p,0,0,205)
if len(sys.argv)>3:
 for r in read(sys.argv[3]):enter('replacement',r['id'],r,1)
output('split-delta.csv','role id signed_kg x y z kmmx kmmy kmmz',net)
d=[sum(t[i]for t in net)for i in (2,6,7,8)]
print('delta kg & first moments',d)
print('relief mass',sum(t[2]for t in net if t[0].startswith('sub')))
rows=[]
for r in base:
 if r['upper']!='mid':continue
 m=float(r['kg']);a=m+d[0]
 cx,cy,cz=[float(r[k])*m+b for k,b in zip('xyz',d[1:])]
 x,y,z=[q/a for q in [cx,cy,cz]]
 u=(x+13)/189;v=y/236;miss=(abs(u)+abs(v))/math.hypot(1/189,1/236)
 f=(1+abs(u))*(1+abs(v))*1.5/4
 tq=a*9.80665*1.5*(.055*.0675+f*math.sqrt(.135*.00635-.00635**2))
 rows.append([r['pose'],r['load'],a,x,y,z,cx,cy,cz,20-p,miss,tq,23.6-tq])
print(rows[0])
output('split-summary.csv','pose load kg x y z kmmx kmmy kmmz remainder_kg worst_lost_corner_mm factored_lip_Nm margin_at23p6_Nm',rows)
delta=next(r for r in csv.DictReader(g.read('studies/g46/results/alloc.csv').decode().splitlines())if r['scope']=='HJ2 90 full root')
extra=float(delta['kg'])
result=[]
for r in rows:
 a=r[2]+extra;c=[v+float(delta[k])*extra for k,v in zip('xyz',r[6:9])]
 result.append([r[0],r[1],a,*[q/a for q in c]])
print('conditional',result[0])
output('conditional.csv','pose load kg x y z',result)
