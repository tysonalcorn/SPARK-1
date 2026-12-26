"""Read the pinned study archives and compare each file to what was used."""
from pathlib import Path
from collections import Counter
import csv,hashlib,zipfile,io,stat
root=Path(__file__).resolve().parents[1]
def digest(b):return hashlib.sha256(b).hexdigest()
def required(t,msg):
    if not t:raise ValueError(msg)
with (Path(__file__).parent/'inputs.csv').open(newline='') as f:rows=list(csv.DictReader(f))
sources={}
for row in rows:
    k=row['archive']
    sources.setdefault(k,[]).append(row)
required(len(rows)==528 and len(sources)==5,'inventory')
for k,rr in sources.items():
    raw=(root/'input'/k).read_bytes()
    h=digest(raw)
    required({n['sha256']for n in rr}=={h},k)
    with zipfile.ZipFile(io.BytesIO(raw))as z:
        required(len(z.namelist())==len(rr) and set(z.namelist())==set(n['member']for n in rr),k)
        for row in rr:
            n=row['member']
            t=Path(n)
            required(not t.is_absolute()and '..'not in t.parts and not stat.S_ISLNK(z.getinfo(n).external_attr>>16),n)
            b=z.read(n)
            p=root/row['study']/n
            required(p.is_file()and not p.is_symlink()and len(b)==int(row['bytes']) and digest(b)==row['member_sha256'] and b==p.read_bytes(),n)
    print(k,len(rr),h)
print('Exact input files',len(rows))
