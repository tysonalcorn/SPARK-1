"""Check the delivered review independently from source archives, not a release certificate."""
from vehicle import *
from PIL import Image
import re
for f in [*D.glob('*.csv'),Path('lots.csv'),Path('gates.csv')]:
    rows=read(f)
    assert rows and all(None not in r and None not in r.values()and r.get('release','0')=='0'for r in rows),f
for f in Path('.').glob('*.md'):
    for url in re.findall(r'\]\(([^)]*)\)',f.read_text()):
        if not url.startswith('https://'):assert Path(url).is_file(),(url,f)
o=read(D/'paired-index.csv')
assert [r['id']for r in o]==[r['id']for r in read(D/'view.csv')]
assert len(o)==1977 and len(read(D/'reference.csv'))==2033
assert len(read(D/'loads.csv'))==1344 and len(read(D/'tolerance.csv'))==972
assert abs(sum(float(r['grams'])for r in read(D/'upper.csv'))-9928.27491)<.01
def hits(f,stage):return sum(int(r['hits'])for r in read(D/(f+'.csv')) if r['stage'].startswith(stage))
assert hits('L20','')==34 and hits('bridge','installed')==0
assert hits('neck-order','early driver')==0 and hits('neck-order','late from above')==49
assert hits('neck-order','locator')==2 and hits('neck-order','crown upper 0.15')==8
assert hits('floor','MP400')==349 and hits('floor','RB1')==133
assert hits('containment','corner43 seated')==hits('containment','panel43 seated')==0
pins=[r for r in read(D/'sequence.csv')if r['stage'].startswith('pin ')]
assert len(pins)==60 and all(int(r['hits'])>0 for r in pins)
assert len(read(D/'path.csv'))==24 and min(int(r['hits'])for r in read(D/'path.csv'))==34
for f in D.glob('*.png'):Image.open(f).verify()
for f,n in [('corner43',27),('panel43',29),('bridge-detail',14),('neck-detail',16)]:
    z=D/(f+'.zip')
    with tempfile.TemporaryDirectory()as t:
        d=Path(t)/'a.step';d.write_bytes(zipfile.ZipFile(z).read('assembly.step'))
        b=data(z,'assembly')
        assert len(b)==n
        for v,w in zip(cq.importers.importStep(str(d)).val().Solids(),b,strict=True):
            assert v.isValid()and w.isValid()and abs(v.Volume()-w.Volume())<.1 and max(abs(bb(v)-bb(w)))<.005
        print(f,n,'valid STEP and BREP',flush=True)
a=readorder(D/'paired-body.zip')
for (k,v),r in zip(a.items(),o,strict=True):
    assert k==r['id']and max(abs(bb(v)-np.array(list(map(float,r['bounds'].split())))))<.006 and abs(v.Volume()-float(r['mm3']))<.02,k
print(len(a),'ordered matched body records. No physical release.')

