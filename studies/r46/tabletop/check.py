"""S42 digital checks. Run python3 -B tabletop/check.py at the review root with CadQuery 2.7."""
from pathlib import Path
import csv, hashlib, io, zipfile, math
import cadquery as cq

raw=Path('inputs/SPARK-1-S42-review.zip').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='83417a844a1e21a5525c969d9f52fba3e39832790b431cb9ebde1483e5ed5305'
archive=zipfile.ZipFile(io.BytesIO(raw))
def read(n):
    return archive.read('studies/s42/results/'+n)
def rows(n):
    return list(csv.DictReader(io.StringIO(read(n+'.csv').decode())))
def bounds(s):
    b=s.BoundingBox()
    return [(b.xmin,b.xmax),(b.ymin,b.ymax),(b.zmin,b.zmax)]
def overlap(a,b):
    return sum(abs(p.Volume()) for p in a.intersect(b).Solids())
def hits(a,items):
    aa=bounds(a)
    return [k for k,b in items.items() if all(min(t,w)-max(s,v)>1e-6 for (s,t),(v,w) in zip(aa,bounds(b))) and overlap(a,b)>1e-7]
def assembly(n):
    z=zipfile.ZipFile(io.BytesIO(read(n+'.zip')))
    solids=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    parts={}
    for row,s in zip(rows(n),solids,strict=True):
        a=[x[0] for x in bounds(s)]+[x[1] for x in bounds(s)]
        assert s.isValid() and max(abs(i-j) for i,j in zip(a,map(float,row['bounds'].split())))<1e-4
        parts[row['id']]=s
    return parts
c,l=assembly('corner'),assembly('local')
print('Digital only. Valid BREP and ordered bounds',len(c),len(l))
def tool(d,n,p,u):
    return cq.Solid.makeCylinder(d/2,n,p,u)
u=(0,1,0)
v=(0,0,1)
count=0
for start,length,d in ((5.64,33,4.8),(5.64,95,4.8),(27.64,34,12)):
    for xyz,axis in [((0,10.65,start),v),((0,start,10.65),u)]:
        assert not hits(tool(d,length,xyz,axis),c)
        count+=1
for name,s in l.items():
    if name.endswith('_M3') or name.startswith('spacer_M5'):
        bb=bounds(s)
        base=bb[1][1]+.01
        m3=name.endswith('_M3')
        env=l if m3 else {n:x for n,x in l.items() if not n.startswith(('section','T9'))}
        assert not hits(tool(5.6 if m3 else 9.5,290-base,(sum(bb[0])/2,base,sum(bb[2])/2),u),env)
        count+=1
    if name.startswith(('section','T9')):
        for h in [0,4.25,12,20]:
            assert not hits(s.translate((0,h,0)),{r['id']:l[r['id']] for r in rows('local') if r['group']=='bench envelope'})
            count+=1
assert count==32
print('Nominal corner driver, local seat and coupon records clear',count)
for d in (19.8,20.2):
    result=[hits(tool(d,34,p,a),c) for p,a in [((0,10.65,27.64),v),((0,27.64,10.65),u)]]
    print('Corner axial cylinder diameter',d,'mm, 34 mm from 27.64, conflicts',result)
    assert result==([[],[]] if d<20 else [['worktop'],['worktop']])
# Fault before any loose rail is joined. Its full rectangular swept envelope
# is conservative for pure outward translation. Keep both clamps and other
# unfastened rail in place, without assigning friction or grip capacity.
for tag,part,ident,dim,up,pad,bar in [('A',c,'sample230',2,0,'caulA0','railA0'),('B',c,'second230',1,0,'caulB0','railB0'),('seat',l,'sample230',0,1,'caul0','rail0')]:
    body=part[ident]
    plane=part['worktop']
    b=bounds(body)
    assert abs(b[up][0]-bounds(plane)[up][1])<1e-5
    edge=bounds(plane)[dim][0]
    loss=b[dim][1]-bounds(part[pad])[dim][0]
    cross=body.Center().toTuple()[dim]-edge
    clash=b[dim][0]-bounds(part[bar])[dim][1]
    env={n:s for n,s in part.items() if n!=ident and (n.endswith('230') or n.startswith(('caul','lower','rail','arm','worktop')))}
    start=[round(r[0],5) for r in b];start[dim]-=28.9
    lengths=[round(r[1],5)-x for r,x in zip(b,start)]
    sweep=cq.Solid.makeBox(*lengths,tuple(start))
    assert not hits(sweep,env)
    delta=[0.0]*3;delta[dim]=-26.0
    witness=body.translate(tuple(delta))
    assert not hits(witness,env) and witness.Center().toTuple()[dim]<edge
    delta[dim]=-29.1
    after=hits(body.translate(tuple(delta)),env)
    assert len(after)==2 and all(n.startswith('rail') for n in after)
    print(tag,'outward along minus','XYZ'[dim], 'cauls lose bearing, centroid crosses edge, bar limit mm',*[round(x,5) for x in (loss,cross,clash)],'full swept box to 28.9 mm clear, at 29.1 hits',after)
    assert abs(cross-25)<.001 and abs(loss-20)<.001 and abs(clash-29)<.001
fails=0
for r in rows('full-lip'):
    f=lambda k:float(r[k])
    x=math.radians(f('tilt_deg'))
    # Project the free distance onto a normal to the screw axis.
    avail=(2.63-f('bias_mm'))*math.cos(x)-(3+f('lip')+f('d_grip'))*math.sin(x)
    assert abs((avail-2.5)/math.cos(x)-f('far_lip_margin_mm'))<1e-7
    fails+=avail<2.5
assert fails==36 and len(rows('full-lip'))==144
print('Full lip conflicts',fails,'of 144')
for nut,rail,screw,axis,point,rot in [('a_nut','sample230','a_M5',v,(0,10.65,0),((0,0,3),(0,1,3))),('b_nut','second230','b_M5',u,(0,0,10.65),((0,3,0),(0,3,1)))]:
    q=overlap(c[screw].rotate(*rot,-.5 if axis==v else .5).translate((.1,0,0)),c[rail])
    assert abs(q-.0011596842)<1e-7
    print(rail,'screw overlap at 0.1 mm + 0.5 deg',round(q,9),'mm3')
    for angle in (-6.75,6,6.5,6.75,7):
        s=c[nut].rotate(point,tuple(a+b for a,b in zip(point,axis)),angle)
        tab=overlap(s,c['gusset']);wall=overlap(s,c[rail])
        assert (tab>1e-9)==(abs(angle)>6) and (wall>1e-9)==(abs(angle)==7)
        print(nut,angle,'deg tab and wall overlap mm3',round(tab,10),round(wall,10))
print('No grip, shock or workholding rating follows from these clearance checks.')

