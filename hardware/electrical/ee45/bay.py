"""Cold handling geometry. Inert reservations only."""
from common import *
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
def box(x,y,z,X,Y,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def bounds(t):
    q=t.BoundingBox()
    return (q.xmin,q.ymin,q.zmin,q.xmax,q.ymax,q.zmax)
def fmt(q):return ' '.join(f'{x:.4f}'for x in bounds(q))
def move(q,x):
    a=list(bounds(q));a[3]+=x;return box(*a)
def shaft(x,y,z,L,r):return cq.Solid.makeCylinder(r,L,(x,y,z),(1,0,0))
def mirror(x,y,z,X,Y,Z,s):return box(x,min(s*y,s*Y),z,X,max(s*y,s*Y),Z)
joint=len(sys.argv)==3 and out.name=='joint'
with zipfile.ZipFile(src/('joint.zip'if joint else 'S44-body.zip'))as z:
    g=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
meta={r['id']:r['owner']for r in read('S44-body-index')}
if joint:meta={k:meta.get(k,'L22') for k in g}
else:assert set(g)==set(meta)
def pick(n):return {k:v for k,v in g.items()if meta[k]==n}
cover=pick('cover');keep=pick('keeper');cass=pick('cassette');old=pick('protected volume')
F={k:q for k,q in g.items()if k not in cover|keep|cass|old}
assert [len(t)for t in (cass,cover,keep,old)]==[25,10,10,3]
fbb={k:bounds(q) for k,q in F.items()}
hits=[];screens=[]
def scan(tag,ref,q,obs):
    a=bounds(q);nh=0;nt=0
    for k,v in obs.items():
        b=fbb[k]if k in fbb else bounds(v)
        if any(a[i]+1e-6>=b[i+3]or b[i]+1e-6>=a[i+3]for i in range(3)):continue
        nt+=1
        vol=sum(abs(p.Volume()) for p in q.intersect(v).Solids())
        nh+=int(vol>1e-5)
        hits.append(dict(check=tag,moving=ref,stationary=k,mm3=vol,interference=int(vol>1e-5)))
    screens.append(dict(check=tag,item=ref,bounds=fmt(q),obstacles=len(obs),narrow=nt,hits=nh))
del cass['B60_volume']
cand={};kind={}
def add(k,q,part):
    cand[k]=q;kind[k]=part
add('case',box(-100,-84.5,247.5,199,84.5,391.5),'maximum case')
add('breakout',box(201,-41,286,230,41,347),'electrical allowance')
add('SB50_protection',box(230,-45,302,256,45,345),'electrical allowance')
add('charge_protection',box(230,-42,279,258,42,298),'electrical allowance')
for s in [-1,1]:
    del cass['side_liner_'+str(s)]
    add('liner_'+str(s),mirror(-100,88,251,189.5,93,394,s),'liner')
for z in [277,356]:
    bar=box(200.5,-92,z-6,207.5,92,z+6)
    for s in [-1,1]:
        k=f'{z}_{s}';y=89.25*s
        bar=bar.cut(shaft(200,y,z,8,1.75))
        boss=mirror(190,85.5,z-8,200.5,93,z+8,s).cut(shaft(191,y,z,10,1.5))
        screw=shaft(193.5,y,z,14,1.5).fuse(shaft(207.5,y,z,3,2.75))
        add('lug_'+k,boss,'Al')
        add('M3_'+k,screw,'steel')
    add('stop_'+str(z),bar,'Al')
inventory=[]
for k,q in cand.items():
    m={'Al':.0027,'steel':.00785,'liner':.00016}.get(kind[k],0)*q.Volume()
    if k=='case':m=11100
    if kind[k]=='electrical allowance':m={'breakout':92,'charge_protection':58,'SB50_protection':147}[k]
    inventory.append(dict(item=k,material=kind[k],size=fmt(q),grams=m,x=q.Center().x,y=q.Center().y,z=q.Center().z))
    scan('seated',k,q,{**F,**cover,**keep,**cass,**{i:v for i,v in cand.items()if i<k}})
    scan('service bounds',k,move(q,500),F)
    if k.startswith('M3_'):
        scan('driver after cover',k,shaft(210.5,q.Center().y,q.Center().z,150,5),F|cass|keep|{a:b for a,b in cand.items()if a!=k})
for k,q in cass.items():
    if k.startswith('cheek_'):
        s=1 if k=='cheek_1'else -1
        for j,(w,d,a,b) in enumerate([(93,94.5,247.5,402.5),(79,94.5,246,247.5),(79,81,242.5,246)]):
            scan('service section',k+'_'+str(j),mirror(-105.5,w,a,705,d,b,s),F)
    else:scan('service bounds',k,move(q,500),F)
for s in [-1,1]:
    for y in (65,80,99):
        scan('disconnect cover removed',str(s)+'_'+str(y),mirror(230,45,302,256,y,345,s),F|cass|keep|{k:q for k,q in cand.items()if k!='SB50_protection'})
legacy=[r['obstacle']for r in previous('large-conflicts')if r['stage']=='withdraw'and r['item']=='N40']
assert len(legacy)==len(set(legacy))==57
scan('former station','N40',box(-167,-116,376,24,204,540),F)
scan('OEM occupied 365','chassis',box(-232.5,-272.5,0,232.5,272.5,365),cand)
for delta in [0,.5,1.0,1.5,2.5]:
    scan('pack path tolerance',str(delta),box(-100-delta,-84.5-delta,247.5-delta,699+delta,84.5+delta,391.5+delta),F)
for deg in [-.65,.65]:
    for k,q in (cand|cass).items():scan('roll '+str(deg),k,q.rotate((49,0,241),(50,0,241),deg).translate((30,0,0)),F)
mapping=[]
for k in legacy:
    n=sum(h['interference'] for h in hits if h['stationary']==k and h['check'].startswith('service'))
    mapping.append(dict(EE44_ID=k,location=meta.get(k,'retired or changed'),present=int(k in g),swept_hits=n))
# Study two *separate* electronics volumes while retaining the mechanical backplates.
if joint:
    omits=['1736-E25_UA','1737-E25_UB','1738-E25_UL','1740-E25_US','1741-E25_UM']
    assert all(k in g for k in omits)
    obs={k:v for k,v in (F|cover|keep|cass|cand).items() if k not in omits}
    gauges={'AM':box(-118.5,-115,519.5,118.5,-15,560.5),
       'HC':box(-94.5,16.5,522,94.5,93.5,558),
       'B5':box(-64,25,582.5,64,85,607.5),
       'N10':box(-136,-53.5,406.5,136,53.5,513.5)}
    for k,q in gauges.items():
        scan('electronics',k,q,obs)
        a=bounds(q)
        scan('electronics rear',k,box(a[0]-310,*a[1:]),obs)
    cq.exporters.export(cq.Compound.makeCompound(list(gauges.values())),str(out/'electronics.step'))
    for angle in [.10,.25,.40,.50]:
        for k in ['top','cheek_-1','cheek_1']:
            scan('displaced '+str(angle),k,cass[k].rotate((49,0,241),(50,0,241),angle).translate((30,0,0)),F)
    # Lateral case shifts. Unrestrained clearance must not expose an unlined boss.
    for shift in [0.5,1.0,1.1,2,3.5]:
        scan('bare transverse',str(shift),cand['case'].translate((0,shift,0)),{k:v for k,v in cand.items()if k!='case'})
write('former57',mapping);write('new-parts',inventory);write('fit',screens);write('pairs',hits)
cq.exporters.export(cq.Compound.makeCompound(list(cand.values())),str(out/'service.step'))
print('Joint L22' if joint else 'S44',len(g),len(F),len(cand),len(screens),len(hits),sum(q['present']for q in mapping))
print([(q['check'],q['item'],q['hits'])for q in screens if q['hits']][:40])
