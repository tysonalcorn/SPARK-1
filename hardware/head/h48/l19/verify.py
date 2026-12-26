"""Check archived replay by content. No external calls."""
from pathlib import Path
import zipfile,hashlib,csv,sys,io
z=Path('SPARK-1-L19-review.zip')
m=Path('SPARK-1-L19-FILES.csv')
def h(v):return hashlib.sha256(v).hexdigest()
with zipfile.ZipFile(z)as b:
    rows=list(csv.DictReader(m.open()))
    assert len(rows)==len(b.namelist()) and set(b.namelist())=={r['file']for r in rows}
    for r in rows:
        data=b.read(r['file'])
        assert len(data)==int(r['bytes'])and h(data)==r['sha256']
        if r['file'].endswith('.zip'):
            with zipfile.ZipFile(io.BytesIO(data))as x:assert x.testzip()==None
    print(len(rows),z.name,h(z.read_bytes()),m.name,h(m.read_bytes()))
