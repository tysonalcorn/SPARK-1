"""Fast review checks. Run with Python assertions enabled. No printer or device calls."""
from pathlib import Path
import hashlib,csv,zipfile,io,sys,collections,cadquery as cq
assert __debug__
d=Path(__file__).resolve().parent
def read(path):
    with path.open()as f:return list(csv.DictReader(f))
def table(name):return read(d/'results'/(name+'.csv'))
main=d.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for row in read(d/'inputs.csv'):
    if row['scope']=='main':assert sha(main/row['file'])==row['sha256']
names=[r['id']for r in read(main/'cad/parts.csv')]
assert len(names)==2033
for r in table('sequence'):
    if r['action']=='retire':names.remove(r['id'])
    else:
        assert r['id']not in names
        names.append(r['id'])
assert len(names)==2233 and names==[r['id']for r in table('installed')]
assert len(set(names))==len(names)
assert not {'A60_case','T8_L1_leaf','runner_L','arch_1'}&set(names)
with zipfile.ZipFile(d/'results/Fixed.zip')as z:
    for n,ids in [('assembly',names),('module',[r['id']for r in table('hardware')])]:
        assert z.read(n+'.txt').decode().splitlines()==ids
        solids=cq.Shape.importBrep(io.BytesIO(z.read(n+'.brep'))).Solids()
        assert len(ids)==len(solids)and all(q.isValid()for q in solids)
        print(n,len(solids),'valid records')
assert len(table('exchange'))==55 and max(float(r['error_mm3'])for r in table('exchange'))<.001
assert len(table('fit'))==55 and sum(int(r['intersections'])for r in table('fit'))==0
assert sum(int(r['booleans'])for r in table('fit'))==236
a=table('access')
assert len(a)==324
assert collections.Counter(r['stage']for r in a if r['consistent']=='0')=={'late seat':4,'late top bit':4,'lateral wrench':4,'late pack':1}
for s in ('sole seat','hook seat','reserve seat'):
    print(s,[r['obstruction_mm3']for r in a if r['stage']==s])
assert len(table('fixtures'))==12
assert len(table('mass'))==72 and len(table('support'))==80 and len(table('wheels'))==48
assert all(int(r['release'])==0 for key in ('skin','changes','mass','wheels','support','energy','mission','hardware','strip')for r in table(key))
assert len(table('pigtail'))==12 and sum(bool(r['obstructions'])for r in table('pigtail'))==8
with zipfile.ZipFile(d/'results/skin.zip')as z:
    assert len(z.namelist())==5
    for r in table('skin'):
        if r['source'].startswith('skin.zip/'):assert hashlib.sha256(z.read(r['id']+'.stl')).hexdigest()==r['hash']
assert [r['id']for r in table('skin')[:62]]==[r['id']for r in read(main/'print/index.csv')]
assert len(table('skin'))==67
for p in table('energy'):
    m=[r for r in table('mission')if(r['profile'],r['delayed'])==(p['profile'],p['delayed'])]
    assert len(m)==24 and abs(sum(float(r['Wh'])for r in m)-float(p['Wh']))<.0001
    assert abs(float(p['margin_Wh'])+float(p['Wh'])-1920*.75*.8)<.0001
assert len(table('energy'))==6
assert all(r['disposition']and r['USD_reference'] for r in read(d/'comparison.csv'))
assert len(table('registration'))==17 and all(int(r['clashes'])==0 for r in table('registration'))
assert len(table('balance'))==6 and len(table('dispatch'))==6
assert [round(float(r['remaining_Wh']),2)for r in table('dispatch')]==[210.02,71.01,75.80,-76.64,-761.03,-1042.81]
assert [int(r['hits'])for r in table('integration')]==[0]*6+[2,6,1]+[0]*6+[2]*4
for file,member,count in [('registration','replacement',13),('overlay','overlay',6),('contact','contact',12),('leads','leads',4)]:
    with zipfile.ZipFile(d/('results/'+file+'.zip'))as z:
        q=cq.Shape.importBrep(io.BytesIO(z.read(member+'.brep'))).Solids()
        assert len(q)==count and all(s.isValid()for s in q)
print('All digital invariants passed. No physical release.')
