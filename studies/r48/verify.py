"""Read-only Git object and input archive verification. Use Python 3.12 in the review folder."""
import csv,io,json,zipfile,hashlib,sys
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def obj(kind,data):return hashlib.sha1(kind+b' '+str(len(data)).encode()+b'\x00'+data).hexdigest()
ref=json.loads(Path('branch.json').read_bytes())
assert ref["parents"]==[ref['main']]==['111f0800b9665d278829ec153df25a1536158e7b']
assert ref["branch"]=='refs/heads/research/r47-reviewed-studies'
assert ref['head']==ref['commit']=='9107141694fb33ba82164342ea744df6e87f0ebb'
assert not ref["truncated"] and ref["commit_tree"]==ref["result_tree"]=='6a38624f19e8976c629c27cf4fe00fef2ceb61dc'
exp=Path('expected.csv').read_bytes()
assert sha(exp)=='5173c50cb9ac272f35a3942c122a00c92eb4da2c51782d13473a8f47d9a27e2c'
expected={r['path']:(r['bytes'],r['blob']) for r in rows(exp)}
seen=rows(Path('remote.csv').read_bytes())
assert len(set(r["path"] for r in seen))==ref['rows']==len(seen)==648
found={r['path']:(r['bytes'],r['sha']) for r in seen if r['type']=='blob'}
assert len(found)==len(expected)==608 and found==expected
def gittree(folder):
    q=[r for r in seen if r['path'].rpartition('/')[0]==folder]
    data=b''
    for r in sorted(q,key=lambda r:(r['path']+('/' if r['type']=='tree'else '')).encode()):
        mode=r['mode'];directory=r['type']=='tree'
        assert mode==('040000' if directory else '100644')
        h=gittree(r['path'])if directory else r['sha']
        assert h==r['sha']
        data+=mode.lstrip('0').encode()+b' '+r['path'].split('/')[-1].encode()+b'\0'+bytes.fromhex(h)
    return obj(b'tree',data)
assert gittree('')==ref['result_tree']
print('R47 commit',ref['head'],'only parent and main',ref['main'])
print('Matched',len(found),'remote blobs and sizes,',len(seen)-len(found),'subtrees, modes and root',ref['commit_tree'])
def check(n,h,quantity):
    data=(Path('inputs')/n).read_bytes()
    assert sha(data)==h,(n,sha(data))
    with zipfile.ZipFile(io.BytesIO(data))as z:
        assert len(z.filelist)==len(set(z.namelist()))==quantity and not z.testzip()
        records=[]
        for name in z.namelist():
            raw=z.read(name);count=flags=''
            if name.endswith('.csv'):
                rr=rows(raw);count=len(rr)
                if rr and 'release'in rr[0]:
                    assert all(r['release']=='0'for r in rr),name
                    flags=len(rr)
            records.append((n,name,len(raw),sha(raw),count,flags))
        print(n,h,len(records),'files',sum(isinstance(r[4],int) for r in records),'CSVs',sum(r[4]or 0 for r in records),'rows')
    return records
l=check('SPARK-1-L22-review.zip','9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb',104)
e=check('SPARK-1-EE44-review.zip','96e95b665e89e71b0fbdd637da76c03a51a22950ce49ada5db1825ebdaf15fd1',41)
raw=Path('inputs/SPARK-1-L22-FILES.csv').read_bytes()
assert sha(raw)=='ddb9bfe01f1a730d46fbaab5cec37e62b21ac4e52c2e97710d3b8826505042f1'
assert {r[1]:(r[2],r[3])for r in l}=={r['file']:(int(r['bytes']),r['sha256'])for r in rows(raw)}
with open('members.csv','w',newline='')as f:csv.writer(f,lineterminator='\n').writerows([['archive','path','bytes','sha256','rows','release_zeros']]+l+e)
print('L22 manifest byte counts and digests all match')
