from neck import *
from collections import Counter
def tab(name):return list(csv.DictReader(open(name+'.csv')))
for name,n in [('draft',2013),('joint',1912),('combination',1921),('bench',650),('kit',16),('finish',92),('dress',11),('mix45/joint',2065)]:
 with zipfile.ZipFile(name+'.zip')as a:
    keys=a.read('order.txt').decode().splitlines()
    assert len(keys)==len(set(keys))==n,(name,len(keys))
for name,n in [('access',458),('plates',4),('G44-match',160),('interfaces',345),('turns',2883),('S45-reconcile',1997),('draft-pairs',806),('S45-visibility',2013),('step',45),('integration',1080),('dogleg',155),('mission',28),('temperature',42),('eye',36),('probe',40),('fine',3),('centres',658),('delta',11)]:
 assert len(tab(name))==n,name
assert max(float(x['mm3'])for x in tab('draft-pairs'))<.0001
assert max(float(x['common_mm3'])for x in tab('interfaces'))<.0001
assert not any(int(x['clashes'])for x in tab('G44-match')+tab('tools'))
assert {i['root']for i in tab('S45-visibility')if int(i['n'])==0}=={'1654-D24_exclusion','1704-S25_dummy'}
assert sum(int(i['hits'])for i in tab('eye'))==0
assert sum(int(i['reaches'])for i in tab('fine'))==3
assert len([i for i in tab('S45-ledge')if i['test']=='driver'and float(i['mm3'])<1e-4])==8
assert sum(float(i['mm3'])>1e-4 for i in tab('brake-interference'))==10
assert all(i['valid']=='1'and abs(float(i['difference']))<1e-4 for i in tab('step'))
assert abs(sum(float(i['g'])for i in tab('centres'))-4654.805493)<1e-5
assert abs(sum(float(i['total_g'])for i in tab('plates'))-261.33)<.01
with zipfile.ZipFile('oriented.zip')as a:
 for q in tab('plates'):assert sha(a.read(q['id']+'.stl'))==q['mesh_sha256']
for q in tab('G44-digests'):
 p=Path('branches')/q['file']
 assert sha(p.read_bytes())==q['sha256'] and sha(p.with_suffix('.csv').read_bytes())==q['index']
assert sha(Path('mix45/joint.zip').read_bytes())=='b62204d3262c0a17256b0520f5e95168b5c812062b4e3aaf031b062f19f9e0ad'
for k in ['L23-S45','L23-Head','L23-Detail','L23-Route','L23-Assembly']:
 assert Path('SPARK-1-'+k+'.png').read_bytes().startswith(bytes.fromhex('89504e470d0a1a0a'))
print('L23 source, coverage, contact and rejection checks passed')
