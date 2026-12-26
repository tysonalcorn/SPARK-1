"""Check the  identifiers, ordered solids and outward review ZIP when supplied."""
import zipfile,io,sys,csv,hashlib
from pathlib import Path
from collections import Counter
def data(name):return list(csv.DictReader(open(name+'.csv')))
def h(b):return hashlib.sha256(b).hexdigest()
for n,count in [('receiver',495),('dock',609),('table',753),('stage',100),('tall-rejected',1225)]:
    with zipfile.ZipFile(n+'.zip')as z:
        k=z.read('order.txt').decode().splitlines()
        assert count==len(set(k))==len(k)and not z.testzip()
    print(n,count,h(Path(n+'.zip').read_bytes()))
assert len(data('exchange'))==104
assert len(data('seated'))==1560 and sum(int(x['count'])for x in data('seated'))==0
assert len(data('turns'))==2883
assert len(data('dock-access'))==38
assert Counter(x['variant']for x in data('old-hits'))=={'Cradle':54,'footed':54,'CenterSpace':6}
assert len(data('access'))==588
for case in ['table','footed control']:
    a=[x for x in data('access')if x['receiver']==case]
    assert len([x for x in a if x['phase']=='lower early 125mm bit'and int(x['hits'])==0])==16
    assert len([x for x in a if x['phase']=='lower late bit'and int(x['hits'])])==16
    assert not any(int(x['hits']) for x in a if 'early' in x['phase'])
if len(sys.argv)>1:
    with zipfile.ZipFile(sys.argv[1])as z:
        rows=list(csv.DictReader(open(sys.argv[2])))
        assert len(z.namelist())==len(rows) and {r['file']for r in rows}==set(z.namelist())
        for r in rows:
            b=z.read(r['file'])
            assert len(b)==int(r['bytes']) and h(b)==r['sha256']
            if r['file'].endswith('.zip'):assert zipfile.ZipFile(io.BytesIO(b)).testzip()==None
        print('verified',len(rows),h(Path(sys.argv[1]).read_bytes()),h(Path(sys.argv[2]).read_bytes()))
