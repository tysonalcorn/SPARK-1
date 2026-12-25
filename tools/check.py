"""Content checks for the parked CAD review and original geometry-only meshes."""
from pathlib import Path
import csv, hashlib, io, re, zipfile
import numpy as np
D=Path(__file__).resolve().parent.parent
S=D/'print'
if not __debug__:raise RuntimeError('Run with assertions enabled')
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def sha(raw):return hashlib.sha256(raw).hexdigest()
def manifest():
    listing=(D/'SHA256SUMS').read_text().splitlines()
    for line in listing:
        digest, name=line.split('  ',1)
        path=D/name
        assert path.resolve().is_relative_to(D) and not path.is_symlink()
        assert sha(path.read_bytes())==digest,name
    print('Checked',len(listing),'listed file hashes')

def rotation(up):
 x,y,z=np.eye(3)
 rot={'X':[y,z,x],'-X':[y,-z,-x],'Y':[x,-z,y],'-Y':[x,z,-y],'Z':[x,y,z],'-Z':[x,-y,-z]}
 c,s=np.cos(np.deg2rad(46)),np.sin(np.deg2rad(46))
 rot.update(cheek_front=[z,[s,c,0],[-c,s,0]],cheek_back=[-z,[s,c,0],[c,-s,0]])
 c,s=np.cos(np.deg2rad(115)),np.sin(np.deg2rad(115))
 rot['Y_along']=[[c,0,-s],[-s,0,-c],y]
 c,s=np.array([126.,22.])/np.hypot(126,22)
 rot['cap_normal']=[[c,0,-s],y,[s,0,c]]
 R=np.array(rot[up])
 assert abs(np.linalg.det(R)-1)<1e-12
 return R
def plate(key,r,trial):
 path,name=r['archive'],r['member']
 assert name==key+'.3mf' and r['qty']=='1'
 with zipfile.ZipFile(S/path)as z:
  assert z.namelist().count(name)==1
  raw=z.read(name)
 assert sha(raw)==r['plate_sha256'],key
 with zipfile.ZipFile(io.BytesIO(raw))as m:
  assert sorted(m.namelist())==sorted(['3D/3dmodel.model','[Content_Types].xml','_rels/.rels'])
  xml=m.read('3D/3dmodel.model')
 assert xml.count(b'<item ')==xml.count(b'<object ')==1 and b'unit="millimeter"'in xml
 assert b'<item objectid="1"'in xml and b'transform=' not in xml and key.encode() in xml
 v=np.array(re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',xml),float)
 f=np.array(re.findall(rb'<triangle v1="([0-9]+)" v2="([0-9]+)" v3="([0-9]+)"',xml),int)
 assert len(v)==xml.count(b'<vertex ') and len(f)==xml.count(b'<triangle ') and len(f)>0
 lo=v.min(0);hi=v.max(0);dim=hi-lo;edge=min(lo[:2].min(),256-hi[:2].max())-8
 assert np.max(np.abs((lo+hi)[:2]-256))<.002 and abs(lo[2])<.002 and edge>5 and hi[2]<=256,key
 a,b,c=v[f].transpose(1,0,2)
 vol=np.einsum('ij,ij->',a,np.cross(b-a,c-a))/6.
 assert vol>0
 span=vd=''
 if trial:
  bounds=np.array(trial['bounds_mm'].split(),float)
  span=round(float(np.max(abs(np.ptp(v@rotation(r['up']),axis=0)-(bounds[3:]-bounds[:3])))),7)
  vd=round(abs(vol/float(trial['volume_mm3'])-1)*100,6)
 return dict(x_mm=dim[0],y_mm=dim[1],z_mm=dim[2],triangles=len(f),mesh_edge_less_8mm=edge,CAD_span_error_mm=span,volume_error_pct=vd)
def review():
    rows=read(D/'cad/parts.csv')
    assert len(rows)==len(set(r['id'] for r in rows))==2033
    assert [int(r['position']) for r in rows]==list(range(1,2034))
    items=read(S/'index.csv')
    assert len(items)==len(set(r['id'] for r in items))==62
    for arc in set(r['archive'] for r in items):
        with zipfile.ZipFile(S/arc)as f:
            assert sorted(f.namelist())==sorted(r['member'] for r in items if r['archive']==arc)
    for r in items:
        a=rows[int(r['position'])-1]
        assert a['id']==r['id'] and a['module']==r['module']
        result=plate(r['id'],r,a)
        for k,v in result.items():
            assert abs(v-float(r[k]))<=.001,(r['id'],k)
        assert float(r['historic_edge_mm'])>5
    print('Checked 2,033 registered occurrences and 62 geometry-only plate members')
    print('No slicing, physical validation or approval for use')
if __name__=='__main__':
    manifest()
    review()
