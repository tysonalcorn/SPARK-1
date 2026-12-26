"""Restore six exact source archives in a new folder. See PUBLIC.md for the pinned R47 checkout.
Offline, standard library only. No simulation or machine control runs during restoration.
"""
import sys,csv,io,hashlib,zipfile,zlib
from pathlib import Path,PurePosixPath

HERE=Path(__file__).resolve().parent
R47='9107141694fb33ba82164342ea744df6e87f0ebb'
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


def rebuild(root,previous,base=None):
    sources='studies/r48/sources/'
    ledger=parse(read(root,sources+'members.csv','107b2bf6702d271e17bac24d27084ef310530c0fa91f059eea35b65eb39ebe01'))
    catalog=parse(read(root,sources+'archives.csv','0e0142e63b102bb60267305459261d7237598b8d2d7268e6b2c8cdcc6c4aa5e1'))
    require(len(ledger)==480 and len(catalog)==6,'incomplete source ledger')
    roots={'self':root,R47:previous}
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
            b=read(src,line['candidate_path'],line['sha256'])
            require(len(b)==int(line['bytes']),name)
            group[name]=b
        require(len(group)==int(arc['members']),key)
        frozen[arc['name']]=make(arc,group)
    inputs={}
    for item in parse(files['R48']['inputs.csv']):
        name=item['original']
        b=frozen[name] if name in frozen else read(root,'studies/r48/inputs/'+name,item['sha256'])
        require(len(b)==int(item['bytes']) and digest(b)==item['sha256'],name)
        inputs[item['replay_name']]=b
    require(len(inputs)==8,'incomplete independent review inputs')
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
    for label,group in files.items():
        for n,b in group.items():emit(out,label+'/'+n,b)
    for n,b in inputs.items():emit(out,'R48/'+n,b)
    print('Restored 480 source members and eight review inputs. Digital studies only.')

if __name__=='__main__':
    require(len(sys.argv)==3,'restore.py PATH_R47 NEW_OUTPUT')
    restore(*(Path(arg).resolve()for arg in sys.argv[1:]))

