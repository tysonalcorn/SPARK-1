"""Restore seven exact source archives in a new folder. See PUBLIC.md for the pinned R48 checkout.
Offline, standard library only. No simulation or machine control runs during restoration.
"""
import sys,csv,io,hashlib,zipfile,zlib
from pathlib import Path,PurePosixPath

HERE=Path(__file__).resolve().parent
R48='c4f210eb489f3f927f8636acbfae4317d58f45b8'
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


def unpack_assets(root):
    """Expand only the compressed CAD and the two lossless image pairs. No network."""
    table=parse(read(root,'studies/r49/storage.csv','603421ec2060eb895e6513500581dc8c5fe042c313dc0a48654232b4092fec98'))
    groups={}
    for row in table:
        groups.setdefault(row['logical_path'],[]).append(row)
    require(len(table)==44 and len(groups)==42,'storage inventory')
    assets={}
    for name,entries in groups.items():
        checked(root,name)
        x=entries[0]
        parts=[]
        for index,line in enumerate(entries,1):
            require(int(line['part'])==index and int(line['count'])==len(entries),name)
            require(all(line[q]==x[q] for q in ('encoding','original_bytes','original_sha256')),name)
            data=read(root,line['stored_path'],line['stored_sha256'])
            require(len(data)==int(line['stored_bytes']),name)
            parts.append(data)
        if x['encoding']=='zip':
            require(len(parts)==1 and x['stored_path']==name+'.zip' and name.endswith(('.step','.brep')),name)
            with zipfile.ZipFile(io.BytesIO(parts[0])) as a:
                leaf=PurePosixPath(name).name
                require(a.namelist()==[leaf] and a.getinfo(leaf).file_size==int(x['original_bytes']),name)
                raw=a.read(leaf)
        else:
            require(x['encoding']=='join' and name.endswith('.png') and
                    [r['stored_path'] for r in entries]==[name+'.001',name+'.002'],name)
            raw=b''.join(parts)
        require(len(raw)==int(x['original_bytes']) and digest(raw)==x['original_sha256'],name)
        assets[name]=raw
    return assets

def assets_only(out):
    root=HERE.parents[1]
    require(not out.exists() and not out.is_relative_to(root),'choose a fresh directory outside the checkout')
    assets=unpack_assets(root)
    out.mkdir(parents=True,exist_ok=False)
    for name,data in assets.items():emit(out,name,data)
    print('Recovered',len(assets),'logical assets and verified every SHA-256.')



def rebuild(root,previous,base=None):
    assets=unpack_assets(root)
    sources='studies/r49/sources/'
    ledger=parse(read(root,sources+'members.csv','af370f276e67d8a043de94bd1f1e08c718d29d4f0f0f3ce8f19b0d2685cd5734'))
    catalog=parse(read(root,sources+'archives.csv','9e971cac75962707373064853ff1e5d25bd126bf1a2c5f26739479099a489491'))
    require(len(ledger)==574 and len(catalog)==7,'incomplete source ledger')
    roots={'self':root,R48:previous}
    files={}
    frozen={}
    for arc in catalog:
        key=arc['id']
        group=files[key]={}
        for line in ledger:
            if line['source']!=key:continue
            name=line['input_path']
            require(len(group)==int(line['ordinal']) and name not in group,name)
            src=roots[line['ref']]
            if base and line['decision']=='base':src=base
            path=line['candidate_path']
            if line['ref']=='self' and path in assets:
                b=assets[path]
                require(digest(b)==line['sha256'],path)
            else:
                b=read(src,path,line['sha256'])
            require(len(b)==int(line['bytes']),name)
            group[name]=b
        require(len(group)==int(arc['members']),key)
        frozen[arc['name']]=make(arc,group)
    inputs={}
    prefix='studies/r49/inputs/'
    for item in parse(files['R49']['inputs.csv']):
        name=item['name']
        if name.startswith('SPARK-1-EE46-'):continue # predecessor, outside this public batch
        b=frozen[name] if name in frozen else read(root,prefix+name,item['sha256'])
        require(len(b)==int(item['bytes']) and digest(b)==item['sha256'],name)
        inputs['SPARK-R49-independent-review/inputs/'+name]=b
    require(len(inputs)==8,'missing R49 study sources')
    l24='SPARK-1-L24-review/'
    inputs[l24+'SPARK-1-L24-review.zip']=frozen['SPARK-1-L24-review.zip']
    inputs[l24+'SPARK-1-L24-FILES.csv']=read(root,prefix+'SPARK-1-L24-FILES.csv','7d84a531328560958b18f213e7fd4207ffdd7cddcf0a61feb89d008a95308d76')
    inputs['SPARK-R49L-review/inputs/SPARK-1-L24-G46.csv']=read(root,prefix+'SPARK-1-L24-G46.csv','0a4454449f9dacfe76ccc4292495593886c77c1890586552e7341fb8dc7449e1')
    return files,frozen,inputs

def restore(previous,out):
    root=HERE.parents[1]
    for origin in [previous,root]:
        require(not out.is_relative_to(origin),'use a new folder outside both checkouts')
    require(not out.exists(),str(out))
    files,archives,inputs=rebuild(root,previous)
    out.mkdir(parents=True,exist_ok=False)
    for n,b in archives.items():
        emit(out,'archives/'+n,b)
        print(digest(b),n)
    labels={'R49':'SPARK-R49-independent-review','R49L':'SPARK-R49L-review'}
    for label,group in files.items():
        for n,b in group.items():emit(out,labels.get(label,label)+'/'+n,b)
    for n,b in inputs.items():emit(out,n,b)
    print('Restored all 574 members and 11 public replay inputs. Earlier EE46 dependencies excluded. Digital studies only.')

if __name__=='__main__':
    require(len(sys.argv)==3,'restore.py PATH_R48_OR_--assets NEW_OUTPUT')
    if sys.argv[1]=='--assets':assets_only(Path(sys.argv[2]).resolve())
    else:restore(*(Path(arg).resolve()for arg in sys.argv[1:]))
