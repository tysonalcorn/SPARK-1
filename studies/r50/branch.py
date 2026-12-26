"""Read-only Git object and input archive verification. Use Python 3.12 in the review folder."""
import csv,io,json,zipfile,hashlib,sys
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def obj(kind,data):return hashlib.sha1(kind+b' '+str(len(data)).encode()+b'\x00'+data).hexdigest()
ref=json.loads(Path('branch.json').read_bytes())
assert ref["parents"]==[ref['main']]==['111f0800b9665d278829ec153df25a1536158e7b']
assert ref["branch"]=='refs/heads/research/r49-reviewed-studies'
assert ref['head']==ref['commit']=='b6f1fa3e300e79b9a3f19c06bbf9c33b2cc1508b'
assert not ref["truncated"] and ref["commit_tree"]==ref["result_tree"]=='ae5e44b791be241da482140ddbce837ffd59dcab'
exp=Path('expected.csv').read_bytes()
assert sha(exp)=='1e0884e7e3be8d0ac0658a946a362a2873ea21cf07269faad460892be2b60ec5'
expected={r['path']:(r['bytes'],r['blob']) for r in rows(exp)}
seen=rows(Path('remote.csv').read_bytes())
assert len(set(r["path"] for r in seen))==ref['rows']==len(seen)==622
found={r['path']:(r['bytes'],r['sha']) for r in seen if r['type']=='blob'}
assert len(found)==len(expected)==578 and found==expected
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
print('R49C commit',ref['head'],'only parent and main',ref['main'])
print('Matched',len(found),'remote blobs and sizes,',len(seen)-len(found),'subtrees, modes and root',ref['commit_tree'])
