"""High energy narrow proposal B60. Standalone comparison, never a power or mounting release."""
from controlled import *
import cadquery as cq
from math import sqrt
from itertools import product
p,d=map(Path,sys.argv[1:])
def rs(k):return read((d/(k+'.csv')).read_bytes())
e=archive(input_bytes(p,'SPARK-1-EE42-review.zip'))
ref=next(r for r in read(e.read('hardware/electrical/ee42/data/overlap.csv'))if r['profile']=='high' and r['extra_W']=='10' and r['moving_scan_uplift']=='1' and r['door_fraction']=='1'and r['R']=='0.35')
loads=[(float(t['seconds']),float(t['rail_W'])) for t in rs('phase')if t['profile']=='stress']
assert abs(float(ref['minutes'])*60-sum(t for t,w in loads))<1e-4
out=[]
for k,eta,loss,watts in [('raw',1,1,0),('low',1,.2,1),('regulated',.9,1,0),('regulated_best',.92,1,0)]:
    for R,extra,u in product((.15,.35),(0,12),(.65,.70,.75)):
        def input_total(ocv):
            result=[];a=ocv-loss
            for t,w in loads:
                need=(w+extra)/eta+watts
                i=2*need/(a+sqrt(a*a-4*R*need))
                result.append((ocv*i*t/3600,i,a-R*i))
            return sum(r[0]for r in result),max(r[1]for r in result),min(r[2]for r in result)
        Wh,A,V=input_total(42)
        if k=='low'and R==.15 and not extra:assert abs(Wh-1634.19)<.01
        if k=='raw'and R==.35 and not extra:assert abs(Wh-float(ref['payload_Wh']))<.0001
        floor=40 if eta==1 else 33.6
        peak=(max(w for t,w in loads)+extra)/eta+watts
        out.append(dict(variant=k,R=R,unbudgeted=extra,u=u,Wh=Wh,margin_Wh=2880*u*.8-Wh,
             min_case_Wh=Wh/(u*.8),required_usable_fraction=Wh/(2880*.80),A=A,V=V,
             voltage_floor_margin=V-floor,terminal_margin_if_all_R_internal=V+loss-39,
             peak_need_W=peak,OCV_at_floor=floor+loss+R*peak/floor))
write(d,'narrow-energy',out)
mm=[]
for b in ('MP400','Apollo','Hermes'):
    for name,kg in [('B60',12.5),('B60+1',13.5),('LT60',15.5),('N60',16.6)]:
        row=next(x for x in rs('comparison-mass')if x['pack']=='N60'and x['oem']==b)
        for dc in (0,1.4):
            base=float(row['whole_partial_kg'])-16.6-1.4+kg+dc+2.35
            mm.append(dict(base=b,pack=name,pack_mass=kg,regulator=dc,arm_actuators=2.35,
                plate_posts_shell=float(row['retained_reference_only_kg']),tracked=base,remaining=110-base))
write(d,'narrow-budget',mm)
# Rebuild only the original accounting upper, with no supplier bodies.
source=(p/'SPARK-1-S42-review.zip').read_bytes()
assert hashlib.sha256(source).hexdigest()=='83417a844a1e21a5525c969d9f52fba3e39832790b431cb9ebde1483e5ed5305'
frame=archive(source)
g=archive(input_bytes(p,'SPARK-1-G42-frozen.zip'))
cq.Shape._bool_op.__defaults__=(False,)
def solids(blob):return cq.Shape.importBrep(io.BytesIO(archive(blob).read('assembly.brep'))).Solids()
def box(r):return cq.Solid.makeBox(*(r[i+3]-r[i] for i in range(3)),r[:3])
def bb(q):
    a=q.BoundingBox()
    return (a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax)
def apart(a,b):return sqrt(sum(max(0,a[i]-b[i+3],b[i]-a[i+3])**2 for i in range(3)))
gkey='studies/g42/results/'
A={'G-'+r['id']:v for r,v in zip(read(g.read(gkey+'adapter.csv')),solids(g.read(gkey+'Envelope.zip')),strict=True)}
for side in ['front','back']:
    key='studies/s42/results/'+side
    for r,v in zip(read(frame.read(key+'.csv')),solids(frame.read(key+'.zip')),strict=True):
        k=r['id']
        if r['group']=='bench envelope' or k.startswith('post')or '218'in k.split('_'):continue
        A[k]=v if '855'in k.split('_')else v.translate((0,0,45))
assert len(A)==241
legacy={}
for r,v in zip(read(input_bytes(p,'parts.csv')),solids(input_bytes(p,'assembly.zip')),strict=True):
    if r['revision']!='L3' and r['module'] not in ('01-frame','02-carriers','03-battery'):
        legacy[r['position']+'-'+r['id']]=v
legacy.update({k:v for k,v in A.items()if k.startswith('G-')})
F={k:v for k,v in A.items()if k not in ('Fit_T8_U1_front_L','Fit_T8_U1_front_R')}
assert len(F)==239 and len(legacy)==757
views={'stripped':A,'panels_out':F,'tray':legacy}
bounds={k:bb(q)for D in views.values() for k,q in D.items()}
check=[]
def assess(chart,tag,r):
    shape=box(r);D=views[chart];hits=[];nearest='';dist=1.e9
    for lb,k in sorted((apart(r,bounds[k]),k)for k in D):
        if lb>dist+.0001:break
        q=D[k];b=shape.distance(q)
        if b<dist:dist=b;nearest=k
        if lb<.0001:
            col=shape.intersect(q)
            assert col.isValid()
            if sum(abs(v.Volume())for v in col.Solids())>1e-5:hits.append(k)
    check.append(dict(scene=chart,case=tag,limits=' '.join(map(str,r)),n=len(D),hits=len(hits),obstacles=' '.join(hits),gap=dist,nearest=nearest))
for k,(x,y,h)in [('B60L',(300,175,150)),('B60T',(175,150,300)),('N60T',(247,148,313)),('LT60T',(235,168,370))]:
    for z,chart,pad in [(424,'tray',3),(475,'stripped',5),(475,'panels_out',5),(470,'panels_out',10)]:
        # Extra growth maintains the same nominal base reference of 480 in stripped cases.
        r=(-x/2-pad,-y/2-pad,z,x/2+pad,y/2+pad,z+h+2*pad)
        tag=k+'_'+str(pad)
        assess(chart,tag,r)
        if chart!='tray':
            assess(chart,tag+'_draw',r[:3]+(r[3]+500,)+r[4:])
# Upper mated discharge housing gauge. Axial aisle and hand envelopes challenge the upper rail independently.
objects={'vertical':(-92.5,-80,475,92.5,80,785),'discharge':(-57,-26,800,57,26,828)}
for n,t in [('plug',objects['discharge']),('approach',(57,-26,800,295,26,828)),('glove',(57,-38,784,295,38,844)),('lift20',(-92.5,-80,475,92.5,80,805))]:
    for host in ['stripped','panels_out']:assess(host,n,t)
    coupling=box(t).intersect(box(objects['discharge'if n=='lift20' else 'vertical']))
    vol=sum(abs(q.Volume())for q in coupling.Solids())
    check.append(dict(scene='pair',case=n,limits=' '.join(map(str,t)),n=1,hits=int(vol>1e-5),obstacles=('discharge'if n=='lift20'else 'vertical')if vol>1e-5 else '',gap=0 if vol>1e-5 else apart(t,objects['discharge'if n=='lift20' else 'vertical']),nearest='discharge'if n=='lift20'else 'vertical'))
write(d,'narrow-space',check)
cq.exporters.export(cq.Compound.makeCompound([box(v)for v in objects.values()]),str(d/'narrow.step'))
print('Narrow case completed',len(check))

# Alternative nose-forward parking envelope, independent of the preceding plug pose.
nose={'guard':objects['vertical'],'plug':(18,-26,794,132,26,822)}
extra=[]
for k,r in [('plug',nose['plug']),('grip',(100,-38,778,310,38,838)),('grip_extra5',(95,-43,773,315,43,843)),
            ('grip_extra8',(92,-46,770,318,46,846)),('park_axial',(18,-26,794,332,26,822))]:
    assess('panels_out','offset '+k,r)
    test=check[-1]
    for motion,t in [('seated',nose['guard']),('horizontal',(-92.5,-80,475,592.5,80,785)),('lift20',(-92.5,-80,475,92.5,80,805))]:
        intersection=box(r).intersect(box(t))
        vol=sum(abs(s.Volume()) for s in intersection.Solids())
        extra.append(dict(part=k,pack=motion,limits=' '.join(map(str,r)),skeleton_hits=test['hits'],
             skeleton_gap=test['gap'],nearest=test['nearest'],pack_interference_mm3=vol,pack_gap=apart(r,t)))
write(d,'offset',extra)
cq.exporters.export(cq.Compound.makeCompound([box(v)for v in nose.values()]),str(d/'offset.step'))
