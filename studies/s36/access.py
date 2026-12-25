"""Assembly order, contact faces and service probes. Unloaded CAD only."""
from readback import *
import itertools
def box(x,X,y,Y,z,Z):
    return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def shaft(x,y,z,r,L,axis=(0,0,1)):
    return cq.Solid.makeCylinder(r,L,(x,y,z),axis)
def vol(q):
    return sum(abs(s.Volume()) for s in q.Solids())
def XY(x,X,i):
    return sorted([x*i,X*i])
def new(prefix):
    return {k for k in body if k.startswith(prefix)}
# Probe on the as-built lower frame with upper parts absent.
low={r['id']for r,b in zip(rows,bounds)if (r['source']in ('S33','G37')or r['id'].startswith(('rib-0','U24_','beam-','bush_','tie','portal_'))) and (b[2]<415 or r['id'].startswith('portal'))}
deck=new(('pan36','angle_','endbolt_','endnut_','seat_'))
lin=new(('endliner_','mattress','tail_insulator','nose_insulator'))
bare=low|deck
full=set(body)
leaf=new(('S36_apron','T9_L1_leaf_'))
shut=full-new(('D24_exclusion','N40_keepout'))
hood=shut-leaf
rows2=[]
log={}
fixtures={}
def check(stage,key,q,group,expect='',watch=False):
    p=np.array(dim(q))
    ind=np.where(np.max(np.maximum(bounds[:,:3]-p[3:],p[:3]-bounds[:,3:]),axis=1)<-1e-5)[0]
    booleans=0
    detail={}
    for n in ind:
        k=names[n]
        if k not in group:continue
        booleans+=1
        v=vol(q.intersect(body[k]))
        if v>1e-5:detail[k]=round(v,6)
    log.setdefault(stage,group)
    rows2.append(dict(stage=stage,gauge=key,mm=' '.join('%.5f'%v for v in p),
            nearby=booleans,hits=len(detail),obstruction_mm3=round(sum(detail.values()),6),
            obstructing='|'.join(sorted(detail)),criterion='seat on '+expect if expect else 'no intersection',
            consistent=int(set(detail)==({expect}if expect else set())),physical=0))
    if watch:fixtures[key]=q
for i,j in itertools.product((-1,1),repeat=2):
    name=str(i)+'_'+str(j)
    # Head clearance and initial nut tools before deck is lowered into vehicle.
    x,y=i*62,j*60
    check('seat',name,shaft(x,y,238.35,7,300),bare)
    check('late seat',name,shaft(x,y,238.35,7,300),shut)
    axe=i*142.175+39
    check('angle nut',name,shaft(axe,j*36,155,7,72).cut(shaft(axe,j*36,214,3.25,28)),deck)
    check('angle driver',name,shaft(axe,j*36,241.525,5.5,120),deck)
    x,y=i*30,j*94.5
    check('top bit',name,shaft(x,y,404.35,6.5,245),bare|new(('N40','hoop','bridge_','sidepad_', 'column_')))
    check('late top bit',name,shaft(x,y,404.35,6.5,245),shut)
    # Stage a 15mm across socket from below before assigning a permanent holding feature.
    check('under nut',name,shaft(x,y,0,7.5,224.4).cut(shaft(x,y,212,3.5,19)),bare|new(('hoopbolt_',)))
    check('lateral wrench',name,box(x-9,x+9,*XY(85.5,165,j),224.4,230.4),bare)
    check('hoop from above',name,shaft(x,y,404.35,5,180),bare)
    station=('L' if j>0 else 'R')
    e=56 if i==1 else -72
    pad=box(e-9,e+9,*XY(117,126,j),-12,147)
    foot=box(i*62-10,i*62+10,*XY(99,113,j),-12,192)
    for ty,q,on in [('sole',pad,'portal_'+station),('reserve',foot,'tie'+str(i))]:
        check(ty,ty+name,q,shut,watch=True)
        check(ty+' seat',name,q.translate((0,0,.1)),shut,on)
    # Hook must traverse the inside edge before sliding over a tie land.
    stem=box(*XY(33,43,i),*XY(99,111,j),-12,216)
    nose=box(*XY(33,51,i),*XY(99,111,j),208,216)
    hook=stem.fuse(nose)
    check('hook','hook'+name,hook,shut,watch=True)
    check('hook seat',name,hook.translate((0,0,-.1)),shut,'tie'+str(i))
    check('hook raise',name,box(*XY(23,41,i),*XY(99,111,j),-12,217),shut)
    check('hook slide',name,box(*XY(23,51,i),*XY(99,111,j),209,217),shut)
    x=208 if i==-1 else 210
    check('hood driver',name,shaft(x+2.2,j*110,259 if i<0 else 374,4.5,165,(1,0,0)),shut)
check('pack drop','bare',box(-111,189,-85.5,85.5,244,910),bare|lin)
check('pack drop','handling',box(-114,192,-89,89,266,910),bare)
check('late pack','installed',box(-111,189,-85.5,85.5,388,910),shut-new(('padtop','bridge_','hoopbolt_')))
check('front','terminals',box(189,341,-57.5,57.5,268,368),hood)
# Discrete leaf positions after releasing all four fastener assemblies.
for i in (1,3,6,10,20,40,70,100,160,245):
    check('hood off',str(i),body['S36_apron'].translate((i,0,0)),hood)
for k in sorted(new(('J24_returnL0','J24_returnL1','J24_returnR0','J24_returnR1','T9_L1_leaf_'))):
    check('leaf service',k,body[k],shut-{k})
for k in sorted(new(('yoke','hub_','ports_','rotor_','tire_','M6_'))):
    check('wheel',k,body[k],full-{k})
for k in sorted((r['id'] for r in rows if r['source']in ('F12','L12','G37'))):
    others={r['id']for r in rows if r['source']!=rows[names.index(k)]['source']}
    check('new interface',k,body[k],others)
for k,q in fixtures.items():
    for l,w in fixtures.items():
        if k<l:assert vol(q.intersect(w))<.0001,(k,l)
save('access',rows2)
save('states',[{'stage':k,'count':len(g),'considered':'|'.join(sorted(g))}for k,g in log.items()])
save('fixtures',[dict(id=k,bounds=' '.join('%.2f'%v for v in dim(q)))for k,q in fixtures.items()])
f=io.BytesIO()
cq.Compound.makeCompound(list(fixtures.values())).exportBrep(f)
with zipfile.ZipFile(D/'contact.zip','w')as z:
    z.writestr(zipfile.ZipInfo('contact.brep',(2026,1,1,0,0,0)),f.getvalue(),compress_type=8)
for r in rows2:
    if not r['consistent']:print(r['stage'],r['gauge'],r['obstructing'][:110])
