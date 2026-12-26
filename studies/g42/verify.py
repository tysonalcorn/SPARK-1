"""Review checks from frozen results. Use assertions. --cad requires CadQuery."""
from pathlib import Path
from decimal import Decimal
import csv,sys,io,hashlib,zipfile,tempfile
s=Path(__file__).resolve().parent
def read(k):return list(csv.DictReader((s/'results'/(k+'.csv')).open()))
files={p.stem:read(p.stem)for p in (s/'results').glob('*.csv')}
assert len(files)==29 and sum(map(len,files.values()))==12748
for k,r in files.items():
    assert all(v['release']=='0'and None not in v and None not in v.values() for v in r),k
def check(k,test,n,bad):
    t=[r for r in files[k] if test(r)]
    assert len(t)==n and sum(int(r['hits'])>0 for r in t)==bad,(k,len(t),bad)
check('phase-seat',lambda v:True,330,0)
check('phase-offset',lambda v:'544.5' in v['case'],512,0)
check('phase-access',lambda v:'544.5'in v['case'],128,0)
check('phase-access',lambda v:'539'in v['case'],128,36)
check('tools',lambda v:v['scope']=='post interfaces',336,32)
check('tools',lambda v:v['scope']=='body only',520,160)
check('plate-access',lambda v:v['scope']=='shifted seats',18,0)
check('plate-access',lambda v:v['scope']=='underside after',8,8)
check('angle',lambda v:'180, 78' in v['case'],36,0)
check('angle',lambda v:'360, 78' in v['case'],36,9)
check('bed',lambda v:True,520,0)
check('loose',lambda v:True,50,40)
def group(k,**terms):return [v for v in files[k]if all(float(v[h])==val for h,val in terms.items())]
for d,n in ((.03,96),(.055,48)):
    t=group('traction',upper_kg=40,drag=d)
    assert len(t)==96 and sum(int(r['screen']) for r in t)==n
for acc,n in ((.3,16),(2.4,0)):
    t=group('support',upper_kg=40,erosion=.04,a=acc)
    assert len(t)==16 and sum(int(r['positive']) for r in t)==n
assert abs(float(group('lane',L=.63,B=.58,envelope_offset=.025,contact_drift=.20,tracking=.1)[0]['side_margin'])-.27277337)<1.e-7
assert abs(sum(float(v['g'])for v in files['adapter'])-4178.477)<.01
assert abs(max(float(v['external_uplift_N'])for v in group('mount',m=40,a=.30))-487.79526)<.001
assert all(int(r['pairs'])==0 for r in group('fits',dz=45))
assert min(float(r['min_mm']) for r in group('phase',z0=544.5) if r['condition']=='combined')>.4287
comp=list(csv.DictReader((s/'comparison.csv').open()))
assert len(comp)==17
for t in comp:
    assert t['canonical']=='EXCLUDED'and t['release']=='0' and None not in t
    if t['unit_usd']!='TBD':
        assert Decimal(t['unit_usd'])*Decimal(t['qty'])==Decimal(t['extended_usd']) and t['source'].startswith('https://')
print('G42: 29 tables, 12748 data records, 17 excluded comparisons')
if '--cad'in sys.argv:
    import cadquery as cq
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    def volume(shape):
        props=GProp_GProps()
        BRepGProp.VolumeProperties_s(shape.wrapped,props,1e-9)
        return props.Mass()
    with zipfile.ZipFile(s/'results'/'Envelope.zip')as z,tempfile.TemporaryDirectory()as d:
        assert set(z.namelist())=={'assembly.step','assembly.brep'} and z.testzip()is None
        p=Path(d)/'a.step'
        p.write_bytes(z.read('assembly.step'))
        a=cq.importers.importStep(str(p)).val().Solids()
        b=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
        assert len(a)==len(b)==9
        for r,u,v in zip(files['adapter'],a,b,strict=True):
            for q in [u,v]:
                assert q.isValid()and abs(float(r['volume'])-q.Volume())<(.1 if q is u else .0001),r['id']
                l=q.BoundingBox()
                assert max(abs(x-float(y))for x,y in zip((l.xmin,l.ymin,l.zmin,l.xmax,l.ymax,l.zmax),r['bounds'].split(),strict=True))<.002
        print('9 ordered gauge solids validated in STEP and BREP')
print('Digital study only. Hold all physical work.')
