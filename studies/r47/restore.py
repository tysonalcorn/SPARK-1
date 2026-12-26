"""Reassemble the twelve frozen ZIPs and original research files in a NEW scratch directory.
python3 -B studies/r47/restore.py PATH_R39 PATH_R44 PATH_R45 NEW_OUTPUT
Read studies/r47/PUBLIC.md first. Offline and file-only, without running the studies.
"""
import sys,csv,io,hashlib,zipfile,zlib
from pathlib import Path,PurePosixPath

HERE=Path(__file__).resolve().parent
R39='242759aabd9d43e75986785785afe4fbe366af1d'
R44='7093402d2629b4ead178030757c29a369f8724f4'
R45='eb71c6e28cead6dc743a9f61861e82b07802c733'
CAD={'assembly.zip':'ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc',
     'parts.csv':'a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50'}

def require(ok,subject):
    if not ok:raise ValueError(subject)
def digest(b):return hashlib.sha256(b).hexdigest()
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def checked(root,n):
    require(str(PurePosixPath(n))==n and '..' not in n.split('/') and not set(':\\')&set(n),n)
    path=(root/n).resolve()
    require(path.is_relative_to(root),n)
    return path
def read(root,n,h):
    data=checked(root,n).read_bytes()
    require(digest(data)==h,'Mismatch '+n)
    return data
def emit(root,n,data):
    p=checked(root,n)
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(data)

def make(src,contents):
    output=io.BytesIO()
    with zipfile.ZipFile(output,'w')as out:
        for name,data in contents.items():
            i=zipfile.ZipInfo(name,tuple(map(int,src['date'].split('-')))+(0,0,0))
            i.create_system=int(src['system'])
            i.external_attr=int(src['mode'],8)<<16
            out.writestr(i,data,compress_type=int(src['compression']),compresslevel=int(src['level']))
    b=output.getvalue()
    require(len(b)==int(src['bytes'])and digest(b)==src['sha256'],
            'Container mismatch for '+src['id']+' under zlib '+zlib.ZLIB_RUNTIME_VERSION)
    return b

def reconstruct(a,b,c,d):
    roots={R39:a,R44:b,R45:c,'self':HERE.parents[1]}
    require(not d.exists() and not any(d.is_relative_to(p)for p in roots.values()),
            'Use a new output directory outside all source trees')
    entries=parse(read(HERE,'sources/members.csv','44b85e272c814c8453767c70b290ca1cb3aa59fefdc0ee769a042999ca1d3226'))
    catalog=parse(read(HERE,'sources/archives.csv','ef3bfca49a31ba79034aa5f8996ba31024b5a6b37ea6de4f644884a09abd0acc'))
    files={row['id']:{}for row in catalog}
    for row in entries:
        contents=files[row['source']]
        require(len(contents)==int(row['ordinal']),row['source'])
        name=row['candidate_path']
        data=read(roots[row['ref']],name,row['sha256'])
        require(len(data)==int(row['bytes']),name)
        contents[row['input_path']]=data
    packed={}
    for src in catalog:
        key=src['id']
        require(int(src['members'])==len(files[key]),key)
        packed[src['name']]=make(src,files[key])
        print(key,src['members'],src['sha256'])
    for n,h in CAD.items():packed[n]=read(roots['self'],'cad/'+n,h)
    for n in ['corner43.csv','corner43.zip','panel43.csv','panel43.zip']:
        packed[n]=files['S43']['studies/s43/results/'+n]
    for k,t in [('S43','studies/s43/results/inputs.csv'),('G43','studies/g43/results/inputs.csv'),
                ('G43','studies/g43/results/additional.csv')]:
        for row in parse(files[k][t]):
            name=row.get('file') or row['name']
            require(digest(packed[name])==row['sha256'],name)
    for k,rows in files.items():
        for n,v in rows.items():
            if k in ('R46','R47'):target=k.lower()+'/'+n
            elif k in ('L20','L21','S43-L21','trade'):target='study/'+k.lower()+'/'+n
            elif k=='S42':continue
            else:target='study/'+n
            emit(d,target,v)
    for n,v in packed.items():
        emit(d,'inputs/'+n,v)
        for r in ['R46','R47']:
            if n in {t['name']for t in parse(files[r]['sources.csv'])}:emit(d,r.lower()+'/inputs/'+n,v)
    (d/'work').mkdir()
    print('Twelve exact ZIPs restored. No source program executed.')

if __name__=='__main__':
    require(len(sys.argv)==5,__doc__)
    reconstruct(*(Path(n).resolve()for n in sys.argv[1:]))

