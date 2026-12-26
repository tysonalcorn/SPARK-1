"""Recreate the five reviewed study archives outside these checkouts. No network or CAD runtime required."""
import sys,csv,io,hashlib,zipfile,zlib
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
def require(ok,n):
    if not ok:raise ValueError(n)
def digest(b):return hashlib.sha256(b).hexdigest()
def get(root,n):
    require(str(PurePosixPath(n))==n and '..' not in n.split('/') and not set(':\\')&set(n),n)
    p=(root/n).resolve()
    require(p.is_relative_to(root),n)
    return p
def emit(root,n,b):
    p=get(root,n)
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
def table(root,name,sha):
    b=get(root,'studies/r52/'+name+'.csv').read_bytes()
    require(digest(b)==sha,name)
    return list(csv.DictReader(io.StringIO(b.decode())))
def make(src,files):
    raw=io.BytesIO()
    with zipfile.ZipFile(raw,'w')as z:
        for n,b in files.items():
            q=zipfile.ZipInfo(n,tuple(map(int,src['date'].split('-')))+(0,0,0))
            q.create_system=int(src['system'])
            q.external_attr=int(src['mode'],8)<<16
            z.writestr(q,b,compress_type=int(src['compression']),compresslevel=int(src['level']))
    data=raw.getvalue()
    require(digest(data)==src['sha256'] and len(data)==int(src['bytes']),
            src['id']+' container mismatch under zlib '+zlib.ZLIB_RUNTIME_VERSION)
    return data
def unpack(root,r48,r49,r51):
    origins={'self':root,'R48':r48,'R49':r49,'R51':r51}
    storage=table(root,'storage','2238c290b37d726327f47c85fbbc4f71c5a0dbcf0559bdc103f30e5fba3bcca7')
    groups={}
    for item in storage:
        groups.setdefault(item['logical_path'],[]).append(item)
    raw={}
    for n,rows in groups.items():
        w=rows[0];chunks=[]
        for i,j in enumerate(rows,1):
            require(i==int(j['part']) and len(rows)==int(j['count']) and all(j[k]==w[k]for k in ('ref','encoding','original_bytes','original_sha256')),n)
            b=get(origins[j['ref']],j['stored_path']).read_bytes()
            require(digest(b)==j['stored_sha256'] and len(b)==int(j['stored_bytes']),j['stored_path'])
            chunks.append(b)
        data=b''.join(chunks)
        if w['encoding']=='zip':
            with zipfile.ZipFile(io.BytesIO(data))as z:
                leaf=PurePosixPath(n).name if w['ref']=='self' else PurePosixPath(w['stored_path']).stem
                require(z.namelist()==[leaf] and z.getinfo(leaf).file_size==int(w['original_bytes']),n)
                data=z.read(leaf)
        else:require(w['encoding']=='raw',n)
        require(digest(data)==w['original_sha256'] and len(data)==int(w['original_bytes']),n)
        raw[n]=data
    return raw
def rebuild(root,r48,r49,r51,containers=True):
    raw=unpack(root,r48,r49,r51)
    sources=table(root,'archives','a1c29242915d0a8df5c468cc1c92ec6dc5d8f882a991f01a111ec027c6855472')
    members=table(root,'members','b8ab57a00307de60f10ed0c9957f31bf45052cb97ae25f1dff7d1f65d70eb9d8')
    require(set(raw)=={q['logical_path']for q in members},'unmapped bytes')
    groups={};frozen={}
    for r in sources:
        key=r['id'];d=groups[key]={}
        for row in members:
            if row['source']!=key:continue
            n=row['input_path'];data=raw[row['logical_path']]
            require(n not in d and len(d)==int(row['ordinal']) and len(data)==int(row['bytes'])and digest(data)==row['sha256'],n)
            d[n]=data
        require(len(d)==int(r['members']),key)
        if containers:frozen[r['name']]=make(r,d)
        print(key,len(d),'members verified',r['sha256']if containers else 'extracted only',flush=True)
    require(len(groups)==5 and sum(map(len,groups.values()))==len(members),'count')
    return groups,frozen
if __name__=='__main__':
    require(len(sys.argv)in [5,6] and (len(sys.argv)==5 or sys.argv[5]=='--members-only'),
            'restore.py R48_ROOT R49_ROOT R51_ROOT NEW_DIRECTORY [--members-only]')
    root=HERE.parents[1]
    r48,r49,r51,out=(Path(a).resolve()for a in sys.argv[1:5])
    require(not out.exists() and all(not out.is_relative_to(p)for p in (root,r48,r49,r51)),'use a new directory outside all checkouts')
    groups,frozen=rebuild(root,r48,r49,r51,len(sys.argv)==5)
    out.mkdir(parents=True)
    for n,b in frozen.items():emit(out,'input/'+n,b)
    for k,d in groups.items():
        for n,b in d.items():emit(out,k+'/'+n,b)
    print('Verified extracted originals. No physical release.')

