"""Create a separate vertical-orientation geometry comparison. This only rotates S39 triangle coordinates."""
from pathlib import Path
import numpy as np,zipfile,csv,struct,hashlib
root=Path('../s39/results')
with zipfile.ZipFile(root/'skin.zip') as z,zipfile.ZipFile('results/upright.zip','w') as out:
 for r in csv.DictReader(open(root/'skin.csv')):
    if r['id'].startswith('practice'):continue
    name=r['id']+'.stl'
    blob=z.read(name)
    assert hashlib.sha256(blob).hexdigest()==r['hash']
    n=struct.unpack_from('<I',blob,80)[0]
    ar=np.frombuffer(blob[84:],dtype=[('normal','<f4',(3,)),('tri','<f4',(3,3)),('attr','<u2')]).copy()
    sign=1 if r['up']=='+Y' else -1
    R=np.array([[1,0,0],[0,0,-sign],[0,sign,0]])
    assert len(ar)==n and np.linalg.det(R)==1
    t=ar['tri'].astype('f8')@R
    t-=t.min(axis=(0,1))
    size=t.max(axis=(0,1))
    assert max(size)<240 and abs(size[2]-float(r['bed_y']))<.001
    t+=np.array([(256-size[0])/2,(256-size[1])/2,0])
    ar['tri']=t
    ar['normal']=ar['normal']@R
    assert np.max(abs(t-ar['tri']))<1.e-5
    out.writestr(zipfile.ZipInfo(name,(2026,1,1,0,0,0)),blob[:84]+ar.tobytes(),compress_type=8)

