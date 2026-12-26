"""Local replay input from this tree. No network or device I/O."""
import csv,hashlib,io,zipfile,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
EXPECTED="ebd70ec304605c3375ce41aead01f885956cc0ba5fba8caa0bc8e0a9f45c440f"
INDEX="95eb65f3756f5bd00b530d77350dc12cd7386f399fb5d928ab4c8c45bb1a9ed6"
def sha(data):return hashlib.sha256(data).hexdigest()
def restore():
    index=(HERE/"S40-files.csv").read_bytes()
    if sha(index)!=INDEX:raise ValueError("S40 file list changed")
    files=list(csv.DictReader(io.StringIO(index.decode())))
    memory=io.BytesIO()
    with zipfile.ZipFile(memory,"w") as archive:
        for row in sorted(files,key=lambda r:r["path"].split("/")):
            path=row["path"]
            item=(ROOT/path).resolve()
            if not item.is_relative_to(ROOT):raise ValueError(path)
            data=item.read_bytes()
            if sha(data)!=row["sha256"] or len(data)!=int(row["bytes"]):
                raise ValueError("Source drift. Use a clean byte-preserving checkout. "+path)
            info=zipfile.ZipInfo(path,(2026,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o600<<16
            archive.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    result=memory.getvalue()
    if sha(result)!=EXPECTED:
        raise ValueError("Container differs after matching all members. Check zlib version "+zlib.ZLIB_RUNTIME_VERSION)
    destination=HERE/"inputs"/"SPARK-1-S40-review.zip"
    destination.parent.mkdir(exist_ok=True)
    if destination.exists():
        if destination.read_bytes()!=result:raise FileExistsError("Different local input already present")
    else:
        with destination.open("xb")as f:f.write(result)
    print("Verified",len(files),"files",len(result),"bytes",sha(result))
if __name__=="__main__":restore()
