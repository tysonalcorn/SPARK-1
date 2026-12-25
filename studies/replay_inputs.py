"""Repack the two historical CAD inputs pinned by EE34. Never change the checkout."""
from pathlib import Path
from hashlib import sha256
import io, sys, zipfile

root = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1]).resolve()
if not __debug__ or out.is_relative_to(root):
    raise SystemExit('Enable assertions and supply a fresh external output directory')
out.mkdir(parents=True, exist_ok=False)


def subset(prefix):
    return {p.relative_to(root).as_posix():p.read_bytes()
            for p in (root/prefix).rglob('*') if p.is_file() and '__pycache__' not in p.parts}


def pack(name, members, count, mode, level, expected):
    assert len(members) == count
    data = io.BytesIO()
    with zipfile.ZipFile(data,'w') as z:
        for k,b in sorted(members.items()):
            item=zipfile.ZipInfo(k)
            item.create_system=3
            item.external_attr=mode << 16
            z.writestr(item,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=level)
    digest=sha256(data.getvalue()).hexdigest()
    assert digest == expected,(name,digest)
    (out/name).write_bytes(data.getvalue())
    print(name,digest)


pack('G35-reviewed.zip',subset('studies/g35'),45,0o600,6,
     'ace91fe417b19da2d2efdbbdc48cb73d66e7bbeff7c679ce37de10587480fe76')

# The frozen input predates the R34 allocation correction. Recreate that
# historical prose in RAM for digest identity only. Read the corrected
# procurement notes in the checkout for the current classification.
h='hardware/head/h48/'
p=h+'l10/'
files=subset(p)
for name in ('MANIFEST.csv','SHA256SUMS','audit.py','bom/README.md','bom/ledger.py','replay.md'):
    k=h+'l9/'+name
    files[k]=(root/k).read_bytes()
old=files.copy()
files[p+'procurement.md']=old[p+'procurement.md'].replace(b'68.2804',b'72.2804')
files[p+'costbuy/README.md']=old[p+'costbuy/README.md'].replace(
    b'68.2804. Classify each source row before pooling. The yaw and mast Picos share an $8 order, of which $4 belongs to historical E-Y-PICO and $4 to catalog S30-B007.',
    b'72.2804.')
for name in ('procurement.md','costbuy/README.md','MANIFEST.csv'):
    k=p+name
    a,b=old[k],files[k]
    assert a!=b
    before,after=sha256(a).hexdigest().encode(),sha256(b).hexdigest().encode()
    if name!='MANIFEST.csv':
        key=p+'MANIFEST.csv'
        files[key]=files[key].replace(str(len(a)).encode()+b','+before,str(len(b)).encode()+b','+after)
    key=p+'SHA256SUMS'
    files[key]=files[key].replace(before,after)
pack('SPARK-1-L10-F-candidate.zip',files,79,0o100644,9,
     '3e0bdeae61ae7b94d68ad25b9199a332b2747e04c175472e3db7a5a7ba0867a6')
