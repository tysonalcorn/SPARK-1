"""Separate negative-space screen in the stripped S42/G42 upright accounting set."""
from controlled import *
import cadquery as c
from itertools import product
c.Shape._bool_op.__defaults__=(False,)
p,d=map(Path,sys.argv[1:])
g=archive(input_bytes(p,'SPARK-1-G42-frozen.zip'))
b=(p/'SPARK-1-S42-review.zip').read_bytes()
assert hashlib.sha256(b).hexdigest()=='83417a844a1e21a5525c969d9f52fba3e39832790b431cb9ebde1483e5ed5305'
s=archive(b)
def items(src,n,k=None):
    table=read(src.read(n+'.csv'))
    seq=c.Shape.importBrep(io.BytesIO(archive(src.read((k or n)+'.zip')).read('assembly.brep'))).Solids()
    return zip(table,seq,strict=True)
geom={r['id']:v for r,v in items(g,'studies/g42/results/adapter','studies/g42/results/Envelope')}
rho={r['id']:float(r['density_g_cm3']) for r in read(s.read('studies/s39/results/parts.csv'))if r['density_g_cm3']!='gauge'}
m=0
for side in ['front','back']:
    for row,v in items(s,'studies/s42/results/'+side):
        k=row['id']
        if k in geom or row['group']=='bench envelope' or '218'in k.split('_'): continue
        geom[k]=v if '855'in k.split('_') else v.translate((0,0,45))
        m+=rho[k]*float(row['mm3'])/1e6
assert abs(m-2.918093)<1.e-6 and len(geom)==241
void=['Fit_T8_U1_front_L','Fit_T8_U1_front_R']
assert set(void)<=geom.keys()
def box(bb):
    x,y,z,X,Y,Z=bb
    return c.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def bounds(v):
    u=v.BoundingBox()
    return (u.xmin,u.ymin,u.zmin,u.xmax,u.ymax,u.zmax)
def clearance(a,b):
    return sum(max(0,a[j]-b[j+3],b[j]-a[j+3])**2 for j in range(3))**.5
cache={k:bounds(v) for k,v in geom.items()}
rows=[]; solids=[]; index=[]
def test(tag,part,v,mode):
    u=bounds(v)
    result=[];near=1e9;who=''
    for lb,k in sorted((clearance(u,w),k)for k,w in cache.items()if k not in void or mode=='closed'):
        if lb>near+.001:break
        s=geom[k]
        dist=v.distance(s)
        if dist<near:near=dist;who=k
        if lb<.001:
            vol=sum(abs(x.Volume())for x in v.intersect(s).Solids())
            if vol>1.e-5:result.append(k)
    rows.append(dict(study=tag,object=part,mode=mode,targets=len(geom)-(0 if mode=='closed'else 2),
       hits=len(result),ids=' '.join(result),gap_mm=near,nearest=who,remaining_skin_kg=m))
def register(name,r):
    v=box(r)
    for x in solids:assert clearance(r,bounds(x))>0
    index.append(dict(part=name,order=len(solids)+1,bounds=' '.join(map(str,r))))
    solids.append(v)
for k in ['N10','N15','N20','H20','G21','N40','N50','N60']:
    _,_,x,y,z,*rest=packs[k]
    for guard in (3,5):
        a=x/2+guard;b=y/2+guard;h=z+2*guard
        r=(-a,-b,480,a,b,480+h);tag=k+'_'+str(guard)
        test(tag,'body',box(r),'closed')
        for state in ['closed','front absent']:
            test(tag,'axial500',box((-a,-b,480,a+500,b,480+h)),state)
        if k=='H20'and guard==3:register('H20 guard',r)
# Regulator is upright. Empty zones above and below reserve inlet and outlet ventilation.
register('upright converter',(-64.6,-42.75,628,64.6,42.75,753.2))
for sgn in [-1,1]:
    # Two blank component comparisons only. No OEM mating, contact or retention details.
    y=sgn*34
    register('inert housing '+str(sgn),(82,y-8.4,580,106.6,y+8.4,588.4))
    for state in ('closed','front absent'):
        test('H20_3','approach '+str(sgn),box((106.6,y-21,563.2,310,y+21,605.2)),state)
for kind,u in [('vent',(-64.6,-47.75,608,64.6,47.75,793.2)),('forward',(-64.6,-47.75,608,564.6,47.75,793.2))]:
    for state in ('closed','front absent'):test('H20_3',kind,box(u),state)
for row,q in zip(index,solids):test('H20_3',row['part']+' registered',q,'closed')
write(d,'skeleton',rows);write(d,'open-index',index)
c.exporters.export(c.Compound.makeCompound(solids),str(d/'loose.step'))
print([(r['object'],r['mode'],r['hits'],round(r['gap_mm'],2)) for r in rows if r['study']=='H20_3'])
