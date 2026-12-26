"""Build or validate the standalone review manifest from the bundle root. Offline, no machine access."""
from pathlib import Path
import hashlib,csv,sys,io,zipfile,collections
from decimal import Decimal
root=Path(__file__).absolute().parents[2]
a='studies/s39/'
b='studies/s39-kit/'
s=a+'results/'
t=b+'results/'
file=root/b/'manifest.csv'
def rows(path):return list(csv.DictReader((root/path).read_text().splitlines()))
def sha(x):return hashlib.sha256(x).hexdigest()
def count(path,n):
    r=rows(path)
    assert len(r)==n and all(d.get('release','0')=='0' for d in r),path
    return r
assert __debug__
m=[]
def add(cat,key,stage='',path='',lot='',qty='',unit='',amount='',status='',hash='',note=''):
    m.append(dict(kind=cat,id=key,stage=stage,path=path,parent=lot,qty=qty,unit=unit,add_USD_ref=amount,disposition=status,sha256=hash,notes=note,release=0))
# Only the three baseline files and the two study folders are within scope.
docs=[root/'LICENSE',root/'BOM.csv',root/'procurement/filament/prices.csv']
for folder in [a,b]:
    docs.extend(f for f in (root/folder).rglob('*') if f.is_file() and f!=file and '__pycache__' not in f.parts)
assert len([p for p in docs if p.is_relative_to(root/a)])==45
for f in sorted(docs):
    path=f.relative_to(root).as_posix()
    assert not f.is_symlink() and not set(['.git','..']).intersection(f.parts)
    add('FILE',path,path=path,qty=f.stat().st_size,unit='byte',status='supplement' if path.startswith(b) else 'unchanged input',hash=sha(f.read_bytes()))
for step,dep,work in [
 ('00','none','Independent restraint for every partial state. No table qualification'),
 ('01','00','Loose sections and captive hardware gauge. No printing release'),
 ('02','01','Stock and drilling review. Resolve corner mating geometry'),
 ('03','02','Map slot nuts and open rails. Rear middle rib deferred'),
 ('04','03','Front lug before rear middle closure. Four carrier nuts preloaded'),
 ('05','04','Base approach and underside access before table obstruction'),
 ('06','02','Separate foot screws before face screws on unloaded detached holder'),
 ('07','05 + 06','Holder from rear then down. Secure feet before upper reservations'),
 ('08','07','Supported inert blank only. No plug or power'),
 ('09','08','Stud then two M5 per tab. Preloaded nuts from 03'),
 ('10','09','One cover at a time with independent support. No attached head')]:
    add('GATE',step,step,b+'S40-review.pdf',status='HOLD',note='Requires '+dep+'. '+work)
lotmap={}
for r in count(s+'lots.csv',22):
    k=r['lot']
    amt=r['partial_reference_usd']
    if amt=='TBD':amt=''
    ids=r['ids'].split()
    assert len(ids)==int(r['installed'])
    for i in ids:
        assert i not in lotmap
        lotmap[i]=k
    status='stock ref' if amt else 'unpriced'
    if k in ('P1','S1','C1','C2','C3','C4'):status='blank below, work TBD'
    if k=='S5':status='material scenario only'
    if k=='C10':status='gauge only'
    add('LOT',k,path=s+'lots.csv',qty=r['purchase_qty'],unit='mm' if k=='R1' else 'set' if k=='R3' else 'each',amount=amt,status=status,note=r['item']+' / '+r['hold'])
for r in count(s+'stock.csv',5):
    add('BLANK',r['stock_mpn'],'02',s+'stock.csv',r['lot'],r['qty'],'blank',r['reference_USD'],'stock ref',note=r['scope'])
for r in count(s+'cuts.csv',3):
    add('CUT',r['blank'],'02',s+'cuts.csv','R1',1,'supplier cut',r['cut_fee_usd'],'cut ref',note='Planned local cuts in mm '+r['local_cuts'])
assert sum(Decimal(str(x['add_USD_ref'] or '0')) for x in m)==Decimal('576.33')
assert len(rows('BOM.csv'))==712
assert len(count(t+'sections.csv',3))==3
assert sum(int(r['installed_mm']) for r in rows(s+'cuts.csv'))==5072
assert len(rows(t+'presets.csv'))==15
for index,r in enumerate(count(s+'parts.csv',331),1):
    i=r['id'];k=lotmap.pop(i)
    stage={'P1':'05','P2':'05','R1':'03','R2':'03','R3':'03','S1':'09','S2':'09','S3':'09','S4':'03','S5':'10','S6':'10','S7':'10','C1':'06','C2':'06','C3':'06','C4':'04','C5':'07' if 'lugbolt' in i else '06','C6':'07','C7':'06','C8':'04','C9':'08','C10':'08'}[k]
    if i.startswith(('post','skid','heel_')):stage='05'
    if i=='rib_-1_415' or i.startswith('rib_415_-1_'):stage='04'
    add('OCCURRENCE',i,stage,s+'parts.csv',k,1,'body',status='digital only',note='BREP '+str(index)+' / '+r['group']+' / bounds '+r['bounds'])
assert not lotmap
n=collections.Counter()
for row in count(t+'plates.csv',21):
    i=row['id']
    sec=i.startswith('section')
    coupon=sec or i.startswith('practice')
    name=t+'sections.zip' if sec else t+'upright.zip' if row['up']=='+Z' else s+'skin.zip'
    key=i+'_'+row['up']
    digest=sha(zipfile.ZipFile(root/name).read(i+'.stl'))
    assert digest==row['mesh_sha256']
    chosen=coupon or row['up']=='+Z'
    n['study' if chosen else 'other']+=Decimal(row['total_g'])
    add('PLATE',key,'01' if coupon else '10',name,'offboard' if coupon else 'S5',1,'mesh',status='coupon only' if coupon else 'orientation study' if chosen else 'excluded alternate',hash=digest,note=i+'.stl / '+row['total_g']+' g / '+row['seconds']+' s / tool T0')
assert n==dict(study=Decimal('965.88'),other=Decimal('4749.24'))
add('SCENARIO','PETG','01+10','procurement/filament/prices.csv','S5 and coupons',2,'kg spool',status='separate',note='USD 43.98 one color with 20% excess, material only. Print rejects, color and real supports open.')
for id,note in [('foundations','Table anchors, jig, independent secondary capture and supplied tool approvals missing'),('L16','Incompatible. USD 33.83 separate'),('L17','Six substitutions and separate receiver. USD 205.63 separate'),('vehicle','2343 parked comparison bodies only. All EE, drive and physical gates open')]:
    add('EXCLUDED',id,path=b+'README.md',status='excluded',note=note)
tests=count(t+'tolerance.csv',160)
assert sum(int(r['interference']) for r in tests if r['challenge']=='fastener X offset')==64
assert sum(int(r['bind']) for r in count(t+'post-angle.csv',128))==48
assert sum(float(r['overlap_mm3'])>0 for r in count(t+'clip.csv',64))==16
assert sum(float(r['majorOverlap_mm3'])>0 for r in count(t+'separate-saddle.csv',8))==1
assert all(float(r['major_or_clearance_overlap_mm3'])>0 for r in count(t+'unmodified.csv',8))
assert round(max(float(r['required_tension_N'])for r in count(t+'support.csv',72)),2)==596.25
assert abs(max(float(r['max_abs_N']) for r in count(t+'head-challenge.csv',64))-2626.626)<0.002
assert len(set((r['kind'],r['id']) for r in m))==len(m)
out=io.StringIO()
w=csv.DictWriter(out,m[0].keys(),lineterminator='\n');w.writeheader();w.writerows(m)
payload=out.getvalue().encode()
if sys.argv[1:]==['--write']:file.write_bytes(payload)
assert file.read_bytes()==payload,'Manifest mismatch. Review files and paths.'
print(len(docs),'files plus manifest',len(m),'rows',sha(payload))

