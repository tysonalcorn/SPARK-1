"""S36 battery and controller interface gauges. No load or tooling release."""
import sys,hashlib,csv
from pathlib import Path
import io,zipfile
import cadquery as cq
import numpy as np
assert __debug__
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
s36,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=False)
assert digest(s36/'Fixed.zip')=='73d5eba59e4301e372f40cbade239a43be0d7d26586455aa50f1f54d8561a9d6'
assert digest(s36/'installed.csv')=='4e8cd04508dbd3688e48d14b34fbe828a74eb1c071c9432ab1129ca24ade765e'
assert digest(s36/'hardware.csv')=='45b51c99799e37d32ba837208529900d9828f44d6e2ec24efaac1b7ed43e8c6c'
def bounds(s):
    b=s.BoundingBox()
    return np.array((b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax))
rows=list(csv.DictReader((s36/'installed.csv').open()))
take={r['id'] for r in csv.DictReader((s36/'hardware.csv').open())}
cq.Shape._bool_op.__defaults__=(False,)
with zipfile.ZipFile(s36/'Fixed.zip') as z:
    body=dict(zip([r['id'] for r in rows],cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
for row in rows:
    assert np.max(abs(bounds(body[row['id']])-np.fromstring(row['bounds'],sep=' ')))<.001
v={k:q for k,q in body.items() if k!='N40_keepout'}
assert len(v)==2232 and len(body)==2233
def write(name,cols,rows):
    with (out/(name+'.csv')).open('w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(cols.split()+['release'])
        for r in rows:
            assert len(cols.split())==len(r)
            writer.writerow(list(r)+[0])
leaf={k for k in v if k.startswith(('T8_L1_leaf','T9_L1_leaf'))}
leaf.add('S36_apron')
assert len(leaf)==9
bb={k:bounds(q) for k,q in v.items()}
report=[]
pairs=[]
def trybox(tag,stage,x,y,z,l,w,h,omit=()):
    a=np.array([x,y-w/2,z])
    b=a+[l,w,h]
    tst=cq.Solid.makeBox(l,w,h,tuple(a))
    near=100
    count=hits=0
    who=''
    for k,q in v.items():
        if k in omit: continue
        count+=1
        lim=bb[k]
        d=np.max(np.maximum(lim[:3]-b,a-lim[3:]))
        if d>near: continue
        dist=tst.distance(q)
        if dist<near: near,who=dist,k
        if d<=0 and dist<.0001:
            vol=sum(abs(p.Volume()) for p in tst.intersect(q).Solids()) if d<-.00001 else 0
            pairs.append([tag,stage,k,round(vol,5)])
            hits+=vol>1e-5
    report.append([tag,stage,x,y,z,l,w,h,count,hits,round(near,5),who or '100mm_or_more'])
def block(x,y,z,L,W,H):
    return cq.Solid.makeBox(L,W,H,(x,y,z))
def rod(x,y,z,d,h):
    return cq.Solid.makeCylinder(d/2,h,(x,y,z))
# Connector orientation in plan. Mated housing sizes plus independent test budgets.
trybox('SB50','axial',190,0,328,81.3,35.1,15.9)
for margin in [0,15,25,30,40]:
    trybox('SB50','lateral_'+str(margin),203.45,0,328,35.1,81.3+2*margin,15.9)
    trybox('PP45','lateral_'+str(margin),212.6,0,288,16.8,41.2+2*margin,8.4)
trybox('SB50','lift_out',199,0,313,201,136,44,leaf)
trybox('PP45','lift_out',201,0,275,199,100,36,leaf)
trybox('bundle','gloved',194,0,270,206,155,100,leaf)
trybox('replacement','cover_off_keep_stop',-111,0,244,750,171,144,leaf|{'N40'})
for d,w in [(102,212),(212,102)]:
    for h in (25,40,60):
        trybox('E2D_'+str(d)+'_'+str(h),'UA',-20-d/2,0,452,d,w,h,{'E25_UA'})
# Counterfactual DT21. Share only the structural ties/ribs, deck, seats, apron.
remove={k for k in take if not k.startswith(('bush_', 'seat_', 'rib-', 'tie', 'pan36', 'S36_apron'))}
write('remove_fixed','id',[[k] for k in sorted(remove)])
for dy in (0,2,4):
    trybox('DT21','transverse_tolerance_'+str(dy),-112-dy,0,256-dy,365+2*dy,100+2*dy,124+2*dy,remove)
trybox('DT21','rail_reserve',-112,0,239,300,74,17,remove)
trybox('DT21','forward_guard_4',-116,0,252,823,108,132,remove|leaf)
trybox('DT21','rise_15',-112,0,256,365,100,139,remove|leaf)
trybox('DT21','front_service_40',253,0,278,40,70,80,remove)
# Maintain the original frame. Give controller and detachable tray separate bounds.
omit={'E25_UA'}
for h in (40,55,60):
    trybox('raised_E2D','height_'+str(h),-79,0,459,102,212,h,omit)
trybox('tray','plate',-89,0,457,122,216,2,omit)
trybox('wire','aft',-119,0,459,40,180,50,omit)
trybox('wire','toward_tray',23,0,459,25,180,50,omit)
trybox('wire','side',-67,119,459,78,26,40,omit)
trybox('drawer','withdraw',-339,0,457,372,216,57,omit|{'J11_SL_panel','J11_SR_panel'})
# Use the actual armature cavity at alternative leading edge width.
trybox('DT21','rise15_through_apron_off',-116,0,252,823,108,147,remove|leaf)
write('interface','name test X0 Ycenter Z0 depth width height neighbors clashes near_mm nearest',report)
write('obstructions','name test other intersection_mm3',pairs)
assert len(report)==37
