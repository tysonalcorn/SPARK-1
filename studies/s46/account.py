# SPDX-License-Identifier: MIT
"""Signed change from the parked G46 80/90 cases, EE47-D loom with S46 crowns."""
from common import *
z=frozen('SPARK-1-EE47-review.zip','cb3734baf25949587e046c03c0b27e0b5b336dd5626fc36b0fca8c5243dd5e6a')
src='hardware/electrical/ee47/'
def rows(f):return read(z.read(src+'tables/D_'+f+'.csv'))
def disk(f):return read(Path(f).read_bytes())
a=[];b=[]
for i in rows('replacement'):
 k=i['part']
 if k.startswith(('new L_cover','new R_cover','old L_cover','old R_cover','saddle L_cover','saddle R_cover')):continue
 a.append([k,*[float(i[j])for j in ['kg','x','y','z']],'EE47D'])
for i in disk('split/check/split-delta.csv'):
 if i['role']=='replacement':a.append([i['id'],*[float(i[k])for k in ['signed_kg','x','y','z']],'S46'])
wr('electrical-delta','part signed_kg x y z study',a)
for r in rows('totals'):
 if float(r['hub_adjust']):continue
 # Reconstruct the same G46 pose by subtracting the exact EE replacement moments.
 srcs=rows('replacement')
 v=float(r['total_kg']);w=float(r['G46_kg'])
 assert abs(sum(float(i['kg'])for i in srcs)+w-v)<1e-5
 n=w+sum(i[1]for i in a)
 xyz=[(v*float(r[k])-sum(float(i[k])*float(i['kg']) for i in srcs)+sum(i[1]*i[j+2]for i in a))/n for j,k in enumerate('xyz')]
 b.append([r['shoulder'],w,v,n,*xyz,110-n,0])
wr('electrical-totals','joint_mm G46_kg EE47D_kg S46D_kg x y z to_110kg release',b)
print(b)
key=Path('delta.csv')
orig=[r for r in disk(key)if not r['id'].startswith('D-')]
for r in orig:
 if r['id']=='P06':
  r.update(component='Power-Sonic PSL-SC-1290 F2 LIC1290',restriction='G46-22 and EE47-D identical reference once only. FR, terminal and series compatibility unverified.')
for i in read(z.read(src+'D-delta.csv')):
 if i['id']=='G46-22':continue
 orig.append(dict(zip(orig[0],[i['id'],'P06 accessory',i['part'],i['installed'],i['unit'],i['USD_each'],i['USD_ext'],i['source'],i['basis'],'EE47-D only, excluded',0])))
for r in [
 ['D-RAIL','G46 and D-SIDE','Relieved rails and T8 rear local changes',2,'pairs','TBD','TBD','results/split-step.csv','Rework or replace before side racks. Shop fit unresolved.','detail of D-SIDE',0],
 ['D-MOUNT','D-SIDE','Two trays and four posts with eight M4 and eight M6 positions',1,'set','TBD','TBD','split/rack_mass.csv','Require a separate capture, slot capacity and terminal support review.','detail of D-SIDE',0],
 ['D-CROWN','four G46 cover blocks','Six printable crowns with ten finish regions',6,'plate jobs','TBD','TBD','split/plates.csv','0.74337kg simulated, reuse 12 fastener axes. Excludes hardware, new fabrication and qualification.','detail of D-SIDE',0],
 ['D-HJ90','HJ2-80 and G46-15','HJ2-90F101D24-BK-EC',1,'joint','859','859','https://store.leadshine.com/products/hj2-90f101d24-bk-ec-harmonic-integrated-actuator','Increment $60 compared to $799. No independent arrest or hardware included.','uninstalled alternative only',0]]:
 orig.append(dict(zip(orig[0],r)))
wr('D-comparison','id qty price_basis reference_usd release',[[r['id'],r['qty'],r['reference_usd_each'],r['extension_usd'],0]for r in orig if r['id']=='P06'or r['id'].startswith('D-') and r['id']!='D-HJ90'])
with key.open('w',newline='')as f:
 w=csv.DictWriter(f,orig[0].keys());w.writeheader();w.writerows(orig)

