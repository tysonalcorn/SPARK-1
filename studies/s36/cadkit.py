"""S36 parked integration study. No manufacturing or operational release."""
import csv,io,zipfile,hashlib,sys
import cadquery as cq
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ref,motor,head,OUT=map(Path,sys.argv[1:])
OUT.mkdir(parents=True,exist_ok=True)
cq.Shape._bool_op.__defaults__=(False,)
def read(f):
    return list(csv.DictReader(f.open()))
def write(f,rows):
    with (OUT/f).open('w')as fp:
        w=csv.DictWriter(fp,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def unzip(f,k):
    with zipfile.ZipFile(f)as z:
        return cq.Shape.importBrep(io.BytesIO(z.read(k))).Solids()
def pin(f,h):
    assert hashlib.sha256(f.read_bytes()).hexdigest()==h,f
def bbox(s):
    b=s.BoundingBox()
    return np.array([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
def overlap(a,b):
    return np.max(np.maximum(a[:3]-b[3:],b[:3]-a[3:]))<-.00001
def fmt(v):return ' '.join('%.4f'%x for x in v)
import math,re
root=ROOT
out=OUT
src={'main':root,'R35':ref,'G37':motor,'L12':head}
mm=bbox
def save(p,rows):write(p+'.csv',rows)
def box(x,X,y,Y,z,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def rod(x,y,z,r,h,v=(0,0,1)):return cq.Solid.makeCylinder(r,h,(x,y,z),v)
def sep(a,b):return max(max(a[:3]-b[3:]),max(b[:3]-a[3:]))
def vol(q):return sum(abs(s.Volume())for s in q.Solids())
def hits(q,assembly,exclude=(),near=None):
    a=mm(q);contact={};tested=0
    for k,s in assembly.items():
        if k in exclude:continue
        b=mm(s) if near is None or k not in near else near[k]
        if sep(a,b)>=-.00001:continue
        tested+=1
        v=vol(s.intersect(q))
        if v>.00001:contact[k]=round(v,6)
    return tested,contact
def brep(p,member,ids=None):
    with zipfile.ZipFile(p)as z:
        if ids is None:ids=z.read(member+'.txt').decode().splitlines()
    return dict(zip(ids,unzip(p,member+'.brep'),strict=True))
def words(p):return [r['id']for r in read(p)]
for row in read(Path(__file__).with_name('inputs.csv')):
    pin(src[row['scope']]/row['file'],row['sha256'])
master=read(root/'cad/parts.csv')
original=brep(root/'cad/assembly.zip','assembly',[r['id']for r in master])
body=original.copy()
origins={k:'S30' for k in body}
ops=[]
def swap(step,drop,adds,n=None):
    for k in sorted(drop):
        del body[k]
        ops.append(dict(step=step,action='retire',id=k,previous=origins.pop(k)))
    assert not set(adds)&set(body),set(adds)&set(body)
    for k,s in adds.items():
        body[k]=s
        origins[k]=step
        ops.append(dict(step=step,action='place',id=k,previous=''))
    if n:assert len(body)==n,(step,len(body),n)
    print(step,len(body),flush=True)
a=ref/'studies/s33/results'
swap('S33',{r['id']for r in read(a/'exchange.csv')if float(r['delta_kg'])<=0},
     brep(a/'Frame.zip','Frame',words(a/'parts.csv')),1995)
h=ref/'hardware/head/h48'
swap('L8',{r['id']for r in master if r['revision']=='L3'},brep(h/'l8/native/C7B.zip','installed'),2020)
for name,d,path,reg,n in [('N9',h/'l9/cad','N9','register',2060),('K10',h/'l10/neck','K10','register',2060),
                          ('F10',h/'l10/design','L10','change',2097),('F12',head,'mounts','register',2240)]:
    removed={r['replaces']for r in read(d/(reg+'.csv'))if r['replaces']}
    if name=='F10':removed.update(['IO14_S_camheadL','IO14_S_camheadR'])
    swap(name,removed,brep(d/(path+'.zip'),'parts'),n)
drop={i for r in read(head/'stays.csv')for i in r['drop'].split('|')if i}
swap('L12',drop,brep(head/'stays.zip','parts'),2212)
axle=brep(motor/'adapter.zip','unskinned',[r['id']for r in read(motor/'adapter.csv')if r['view']=='unskinned'])
drop={k for k in body if k.startswith(('fork_','wheelbolt')) or
         (k.startswith('G25_') and k.split('_')[-1] in ('tire','cap','rear','face','port0','port1','pilot'))}
swap('G37',drop,{k:axle[k]for k in words(motor/'wheel-items.csv')},2206)
g=ref/'studies/g35/results'
gs=brep(g/'cassette.zip','seated',[r['id']for r in read(g/'cassette.csv')if r['view']=='seated'])
leaf={k:q for k,q in gs.items()if k.startswith(('J24_return','T8_L1_leaf','T9_L1_leaf'))}
discard=set(leaf)&set(body)|{'trim_'+k for k in leaf if 'trim_'+k in body}
discard.update(k for k in body if k.startswith(('archbolt_', 'arch_', 'liner_','gate_', 'gatebolt_', 'runner_'))or k=='A60_case')
swap('G35-leaf',discard,leaf)
