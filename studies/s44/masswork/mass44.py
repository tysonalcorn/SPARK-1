# SPDX-License-Identifier: MIT
"""python3 -B mass44.py ROOT_OF_S43_STAGE [PUBLIC_CHECKOUT]
S30 occurrence and mesh files from SPARK-1 111f0800b9665d278829ec153df25a1536158e7b.
A review ledger, never an operating allowance or component selection."""
from pathlib import Path
import csv, hashlib, re, sys
from collections import Counter,defaultdict
here=Path(__file__).resolve().parent
stage=Path(sys.argv[1])
checkout=Path(sys.argv[2]) if len(sys.argv)>2 else None
def read(p,key=None):
    if key:assert hashlib.sha256(p.read_bytes()).hexdigest()==key,p
    with p.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def write(file,rows):
    with (here/file).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def public(path):return checkout/path if checkout else here/Path(path).name
bom={r['line_id']:r for r in read(stage/'BOM.csv','5f50574148171629cc54b30f80777dc9c4de240417d5c4955c954813700c8107')}
occ={r['position']:r for r in read(public('validation/bom-occurrences.csv'),'d1b07634959abdaff99948d57204d446e73f592809f088465c9c918353a1fa1e')}
mesh={r['position']:r for r in read(public('procurement/filament/meshes.csv'),'3d5aa054a2c00bf587b0f6c02a317bbe72cf0bbd8eb942e5f9a64f8d0002627c')}
paired=read(stage/'studies/s43/results/paired-index.csv','0cdd7fc6825358ac74d977fb6d2868aeee51d88ddd90f0544cf41d690f509fd4')
rows=[r for r in paired if r['id'][0].isdigit()]
centers={r['id']:r for r in read(here/'centers44.csv')}
assert len(rows)==len(centers)==1247 and len(occ)==2033 and len(mesh)==62
# Grams per occurrence unless grouped. Published net masses only. No CAD volume multiplier.
refs={
'E-SR':(185,'https://www.pilz.com/eshop/product/750104'),
'PWR-11':(480,'https://eshop.se.com/in/lc1d09bl.html'),
'SENS-01':(116,'https://www.realsenseai.com/wp-content/uploads/2025/09/Intel-RealSense-D400-Series-Datasheet-October-2025.pdf'),
'SENS-02':(110,'https://www.slamtec.com/cn/lidar/tof-lidar'),
'PWR-01':(4500,bom['PWR-01']['evidence']),
'E-MOTOR':(3.7*453.59237,'https://www.nanotec.com/us/en/products/11119-wd14030-4226-50-e3')}
for k,g,n in [('E-UA',900,'teq-300-4818wir'),('E-UB',200,'tep-75-2411wi-cm'),('E-UL-US',200,'tep-75-2415wi-cm'),('E-UM',300,'tep-150-2412wi')]:
    refs[k]=(g,'https://www.tracopower.com/model/'+n)
for k,g,size in [('S',1170,'80F'),('E',800,'70F'),('W',380,'52H')]:
    refs['E-G-'+k]=(g,'https://www.leadshine.com/robot-detail/HJ2-'+size+'101D24-BK-EC.html')
# Working allocation per complete BOM row for components without dependable net weights.
# Subsolids share total equally. Do not infer local internal density or real CG from wrappers.
lots={'COMP-01':(40,50,65),'COMP-03':(25,45,70),'COMP-05':(12,28,55),'COMP-06':(4,10,20),
      'E-SB':(16,40,70),'AUD-01':(3,8,16),'AUD-02':(10,25,50),'AUD-03':(2,4,8),
      'AUD-04':(2,8,18),'AUD-05':(.02,.1,.4),'AUD-06':(1,4,9),'AUD-07':(.1,.3,1),
      'ME-30':(100,250,500),'ME-01':(1600,3600,7200)}
N=Counter(occ[r['id'].split('-',1)[0]]['line_id']for r in rows)
assert N['E-MOTOR']==14 and N['ME-01']==8
def model(r,p,n,k):
    v=float(r['mm3'])/1000
    def a(weights,material,kind,basis,confidence='planning',src=''):
        return (*weights,material,kind,basis,confidence,src)
    if k in ('FR-001','ME-02'):return a([0]*3,'none','exclusion','Access or clearance solid only','nonpart')
    if k in ('FR-052','FR-057','FR-076','FR-091'):
        return a([0]*3,'cable route','owner allowance','Charge the complete USB cable and ends once outside this table','unweighed')
    if k in refs:
        g,src=refs[k]
        note='Net grams per device. Sensitivity only'
        if k=='E-MOTOR':
            g*=2/N[k]
            note='Two drives at 3.7 lb each spread equally over 14 records. No density credit'
        return a([g*.9,g,g*1.1],'mixed','catalog',note,'reference',src)
    if k=='PWR-12':
        return a([22+44,22+58,22+70],'pilot and socket','socket comparison','G7SA 4 pole plus socket alternatives. Actual socket pending','planning','https://www.ia.omron.com/products/family/386/specification.html')
    if k in lots:
        note='Allocated whole-line grams '+str(lots[k])+' divided by '+str(N[k])+' solids'
        if k=='ME-30':note+=' including grip drive and sensing proxy. Arrest excluded'
        if k=='ME-01':note+=' for 4 unloaded caster modules. Actual type TBD'
        return a([g/N[k] for g in lots[k]],'mixed','unspecified',note,'unweighed')
    if p in mesh:
        z=mesh[p]
        assert z['cad_id']==n and z['line_id']==k
        g=float(z['solid_at_1_27_g'])
        feed=float(z['feed_g'])
        return a([min(.60*g,.8*feed),min(g,.95*feed),1.05*g],'PETG proxy','mesh','CAD-matched mesh mass and feed proxy. Installed fraction unmeasured','planning','procurement/filament/meshes.csv')
    if n.startswith('B24_PP45') and 'cap' not in n:
        return a([1,4,10],'connector','unspecified','Per-component allowance including housing or contact','unweighed')
    def metal(m,d,lo,hi,why):
        return a([v*c for c in (lo,d,hi)],m,'shape estimate',why+' g/cm3 '+str((lo,d,hi)))
    def steel():return metal('steel proxy',7.85,6.4,8.15,'Machined or threaded steel equivalent')
    def alum():return metal('aluminum proxy',2.70,2.4,2.85,'Fabricated Al equivalent')
    def polymer():return metal('polymer proxy',1.20,.70,1.42,'Shell or insulating polymer equivalent')
    if k=='STR-03':return metal('7075 proxy',2.81,2.75,2.86,'Uprights per BOM stock assumption')
    if k in ('STR-04','STR-05','ME-ST03','S30-N02'):return steel()
    if k.startswith('ME-'):
        j=int(k[3:])
        if j in (32,33,34,35,36,37):return polymer()
        if j in (3,6,8) or 23<=j<=31:return alum()
        return steel()
    if k.startswith('FR-'):
        j=int(k[3:])
        if j in (48,49,50,51,54,59,79,86,88):return polymer()
        if j in (2,10,13,14,15,16,17,19,21,22,26,35,40,41,42,53,55,56,77,78,85) or 60<=j<=75:return steel()
        return alum()
    if re.search(r'_M[0-9]|_14122|_nut|_bolt|_washer|_clip|_captive|_keeper|_index|_lock|_hex',n):return steel()
    if n.startswith(('E25_hat','IO14_S_camhead','IO14_S_head','IO14_S_back')):return steel()
    if n.startswith(('C24','E25','J24','IO14','B24_pan','B24_gate','B24_collar','B24_crown','B24_way','B24_side','T9','P9')):return alum()
    if n.startswith(('AD_','B24_','D14_','G9_','W9_','S9_')):return polymer()
    raise KeyError((n,k))
out=[]
for r in rows:
    p,n=r['id'].split('-',1)
    t=occ[p]
    assert t['cad_id']==n and t['module']==r['group']
    k=t['line_id']
    lo,mid,hi,m,kind,why,conf,src=model(r,p,n,k)
    c=centers[r['id']]
    assert 0<=lo<=mid<=hi and abs(float(c['volume_mm3'])-float(r['mm3']))<.01
    b=list(map(float,r['bounds'].split()))
    x,y,z=[round((b[i]+b[i+3])/2,5) for i in range(3)]
    out.append(dict(id=r['id'],group=r['group'],line_id=k,position=p,cad_id=n,revision=t['revision'],procurement_id=t['procurement_id'],
                    low_g=round(lo,6),mid_g=round(mid,6),high_g=round(hi,6),x=x,y=y,z=z,cad_x=c['cad_x'],cad_y=c['cad_y'],cad_z=c['cad_z'],
                    z_lo=b[2],z_hi=b[5],mm3=r['mm3'],material=m,method=kind,confidence=conf,basis=why,
                    source=src or 'S43 paired-index and S30 BOM line',post_in_L21=int(k=='S30-N02'),release=0))
write('mass44.csv',out)
groups=[]
for g in sorted(set(r['group'] for r in out))+['shared','outside_L21_carrier_battery']:
    sel=[r for r in out if r['group']==g or g=='shared' or (g.startswith('outside') and not r['post_in_L21'] and r['group'] not in ['02-carriers','03-battery'])]
    groups.append(dict(group=g,records=len(sel),distinct_lines=len(set(r['line_id'] for r in sel)),
                **{k:round(sum(r[k]for r in sel),6)for k in ('low_g','mid_g','high_g')},
                catalog_g=round(sum(r['mid_g'] for r in sel if r['method']=='catalog'),6),release=0))
write('groups44.csv',groups)
print(Counter(r['method']for r in out))

