"""Run python3 -B panel/check.py from R45, with CadQuery 2.7. Digital study only."""
import csv, io, math
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import cadquery as cq

def sha(data):
    return sha256(data).hexdigest()
def source(name, fingerprint):
    data=(Path('inputs')/('SPARK-1-'+name+'.zip')).read_bytes()
    assert sha(data)==fingerprint
    return ZipFile(io.BytesIO(data))
def rows(z,p):
    return list(csv.DictReader(io.StringIO(z.read(p).decode('utf-8-sig'))))
def sub(path):
    return ZipFile(io.BytesIO(s.read(path)))
s=source('S41-review','39121fe2dd702beaaa3b7efb63d26131670083da924e2da9b776dfc826714c91')
r=source('R44-independent','c03d737bc136612c61ffe5eb4b46c574d91a1c8599fa99df305ec01c7c1e195b')
old,kit,new=['studies/'+i+'/results/' for i in ('s39','s39-kit','s41')]
manifest={j['path']:j['sha256'] for j in rows(r,'S40-files.csv')}
for p in [old+'Fixture39.zip',old+'parts.csv',old+'skin.zip']+[kit+n for n in ('sections.zip','upright.zip','plates.csv','presets.csv')]:
    assert sha(s.read(p))==manifest[p]
jobs=rows(s,kit+'plates.csv')
proof=[t for t in rows(r,'slice-audit.csv') if t['variant']=='recorded']
assert len(jobs)==len(proof)==21
for j,v in zip(jobs,proof):
    path=(kit+'sections.zip' if j['id'].startswith('section') else kit+'upright.zip' if j['up']=='+Z' else old+'skin.zip')
    assert sha(sub(path).read(j['id']+'.stl'))==j['mesh_sha256']
    assert all(v[k]==val for k,val in j.items()) and v['release']=='0'
a,b=rows(s,kit+'presets.csv'),rows(s,new+'profile-urls.csv')
assert len(a)==len(b)==15
for x,y in zip(a,b):
    if x!=y:
        assert x['name'] in ['fdm_filament_common','fdm_filament_pet']
        assert dict(x,source=x['source'].replace('OrcaFilamentLibrary/','Flashforge/'))==y
use=[j for j in jobs if j['up']=='+Z' or j['id'].startswith('practice')]
print('S40 to S41: 0/21 job changes. R44 recorded rows reused, no slicing. Profile link fixes:',sum(x!=y for x,y in zip(a,b)))
print('Comparison only: %d jobs, %.2f g, %d s, edge %.3f mm, Z %.2f mm' % (len(use),sum(float(t['total_g']) for t in use),sum(int(t['seconds']) for t in use),min(float(t['edge_after_half_mm']) for t in use),max(float(t['max_deposited_z']) for t in use)))

def limits(body):
    b=body.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def meets(a,b):
    return all(min(a[j+3],b[j+3])-max(a[j],b[j])>1e-6 for j in range(3))
def clash(v,w):
    return sum(c.Volume() for c in v.intersect(w).Solids())>1e-6
# Serial OCC to keep many small independent checks inexpensive.
cq.Shape._bool_op.__defaults__=(False,)
items=rows(s,new+'tower.csv')
part=cq.Shape.importBrep(io.BytesIO(sub(new+'tower.zip').read('assembly.brep'))).Solids()
assert len(part)==len(items)==348
P={t['id']:v for t,v in zip(items,part)}
G={t['id']:t['group'] for t in items}
B={n:limits(v) for n,v in P.items()}
prior={v['id']:v for v in rows(s,old+'parts.csv')}
stations=[t[4:] for t in P if t.startswith('tab_')]
assert len(stations)==16
stock=[k for k in P if G[k] in ('tab','panel','skin_hardware','mount','stop')]
for k in stock:
    assert max(abs(t-b) for t,b in zip(map(float,prior[k]['bounds'].split()),B[k]))<0.001
    assert abs(P[k].Volume()-float(prior[k]['cm3'])*1000)<0.006
print('S41 vs prior fixture: unchanged volume and bounds in',len(stock),'panel station parts including eight skins.')
def clear(v,omit=(),bare=False):
    box=limits(v)
    return not any(k not in omit and (not bare or G[k] not in ('skin_hardware','panel')) and meets(box,B[k]) and clash(v,w) for k,w in P.items())
def centre(k):
    b=B[k]
    return [(l+h)/2 for l,h in zip(b[:3],b[3:])]
def sign(x):
    return 1 if x>0 else -1
stats=Counter()
clip_clearance=[]
cases=[(0.,0.),(.05,.5),(.15,.9)]
for tag in stations:
    x,y,z=centre('tab_'+tag)
    i,j=sign(x),sign(y)
    post=P[f'post{i}_{j}']
    bolt=P['T9_'+tag+'_M3']
    clip=P['T9_'+tag+'_clip']
    tab=P['tab_'+tag]
    skin=next(P[k] for k in P if G[k]=='panel' and B[k][0]<x<B[k][3] and B[k][1]<y<B[k][4] and B[k][2]<z<B[k][5])
    def rod(z0,depth,diam):
        return cq.Solid.makeCylinder(diam/2,255-depth,(x,j*depth,z0),(0,j,0))
    stats['M3 open']+=clear(rod(z,168.95,5.6))
    for d in (4.25,4.58):
        v=bolt.translate((0,j*d,0))
        stats[d,'clip collision']+=clash(v,clip)
        stats[d,'tab collision']+=clash(v,tab)
        if d==4.25:
            clip_clearance.append(v.distance(clip))
    for off,angle in cases:
        q=tab.rotate((x,y,z),(x,y+1,z),angle).translate((off,0,0))
        # Tab tap moves in X. Ask if captive screw and clip could float together relative to fixed skin.
        if off:
            for item,name in [(bolt,'M3'),(clip,'clip')]:
                stats[off,name+' skin clash']+=clash(item.translate((off,0,0)),skin)
            stats[off,'stop bind']+=clash(P['stop_'+tag].translate((off,0,0)),post)
        for h in (-9,9):
            suffix=tag+'_'+str(h)
            key='spacer_M5_'+suffix
            screw=P[key]
            nut=P['spacer_nut_'+suffix]
            zz=centre(key)[2]
            if off==.15:
                stats["adverse"]+=clash(screw,q.translate((.01,0,0)))
            if off==0:
                stats[off,"following nut bind"]+=clash(nut,post)
                tool=rod(zz,162.251,9.5)
                stats['M5 open']+=clear(tool,bare=True)
                stats['M5 closed']+=clear(tool)
            dx=off+(zz-z)*math.sin(math.radians(angle))
            if off:
                stats[off,'following nut bind']+=clash(nut.translate((dx,0,0)),post)
            stats[off,'following bind']+=clash(screw.translate((dx,0,0)),post)
            stats[off,'post-centred bind']+=clash(screw,q) or (not off and clash(screw,post))
print('Driver gauges clear: M3 installed %d/16, M5 before skin %d/32, M5 skin on %d/32.'%(stats['M3 open'],stats['M5 open'],stats['M5 closed']))
for d in (4.25,4.58):
    print('M3 draw %.2f mm: clip hits %d/16, tab hits %d/16.'%(d,stats[d,'clip collision'],stats[d,'tab collision']))
for off,deg in cases:
    a=math.radians(deg)
    shift=off+9.5*math.sin(a)
    margin=.30-math.hypot(shift,9.5*(1-math.cos(a)))
    print('Bias %.2f mm roll %.1f deg: M5 worst shift %.6f mm. Following post hits %d/32 (nut %d), centred hits %d/32. Centred radial tab allowance %.6f mm.'%(off,deg,shift,stats[off,'following bind'],stats[off,'following nut bind'],stats[off,'post-centred bind'],margin))
    if off:
        print('M4 following stop hits %d/16. M3 and clip translated by bias relative to fixed panel: %d screw, %d clip hits in 16.'%(stats[off,'stop bind'],stats[off,'M3 skin clash'],stats[off,'clip skin clash']))
print('Minimum drawn screw-to-clip distance at 4.25 mm pull %.6f mm. At +0.16 mm tab bias / 0.9 deg roll, post-centred M5 tab hits %d/32.'%(min(clip_clearance),stats['adverse']))
# Individually supported panel, neighbors present. Include first 0.5 and 6 mm of opening.
poses=[(dy,0) for dy in (.5,1,2,5,6,8)]+[(8,dx) for dx in (2,7,30,70,120,165,200)]
for k in P:
    if G[k]!='panel':
        continue
    x,y,z=centre(k)
    moving={k:P[k]}
    for t in stations:
        px,py,pz=centre('tab_'+t)
        if sign(x)==sign(px) and sign(y)==sign(py) and B[k][2]<pz<B[k][5]:
            for suffix in ('M3','clip'):
                key='T9_'+t+'_'+suffix
                moving[key]=P[key].translate((0,sign(y)*4.25,0)) if suffix=='M3' else P[key]
    assert len(moving)==5
    for dy,dx in poses:
        stats['release collision']+=not all(clear(v.translate((sign(x)*dx,sign(y)*dy,0)),moving) for v in moving.values())
print('Individual panels with two drawn screws and clips, outward 8 then lengthwise 200 mm: %d/%d sampled poses hit. No continuous motion proof.'%(stats['release collision'],8*len(poses)))
print('Digital clearances only. No released parts or qualified retention, support, torque, thermal or tolerance limit.')

