"""Read-only Git object and input archive verification. Use Python 3.12 in the review folder."""
import csv,io,json,zipfile,hashlib,sys
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def obj(kind,data):return hashlib.sha1(kind+b' '+str(len(data)).encode()+b'\x00'+data).hexdigest()
ref=json.loads(Path('branch.json').read_bytes())
assert ref["parents"]==[ref['main']]==['111f0800b9665d278829ec153df25a1536158e7b']
assert ref["branch"]=='refs/heads/research/r51-reviewed-studies'
assert ref['head']==ref['commit']=='9e360bd69fd934ac3db8ad5fab34631f86e415ec'
assert not ref["truncated"] and ref["commit_tree"]==ref["result_tree"]=='7ba856364640c7e437200dd7c3de9b263b544616'
exp=Path('expected.csv').read_bytes()
assert sha(exp)=='2c60d5cb1a32a2fc18b426008d3ecf4b82b5f4c8ce4655b142d2bf6b9a6db392'
expected={r['path']:(r['bytes'],r['blob']) for r in rows(exp)}
seen=rows(Path('remote.csv').read_bytes())
assert len(set(r["path"] for r in seen))==ref['rows']==len(seen)==785
found={r['path']:(r['bytes'],r['sha']) for r in seen if r['type']=='blob'}
assert len(found)==len(expected)==739 and found==expected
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
print('R51C commit',ref['head'],'only parent and main',ref['main'])
print('Matched',len(found),'remote blobs and sizes,',len(seen)-len(found),'subtrees, modes and root',ref['commit_tree'])
