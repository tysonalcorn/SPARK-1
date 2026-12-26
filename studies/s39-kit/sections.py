"""Crop actual BREP sections at three screw pitches with the matching model Z layer phase."""
import sys,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'s39'))
from core import *
from collections import Counter
src=Path('../s39/results')
p=readin(src/'parts.csv',src/'Fixture39.zip')
mm=[]
with zipfile.ZipFile('results/sections.zip','w')as out:
 for panel,side,a,b,z,pitch,datum in [('Fit_IO14_S_skin_R',-1,684.35,748.35,699,34,614.35),('J11_SL_panel',1,490,605,505,85,405),('Fit_IO14_S_skin_L',1,622.35,748.35,637,96,614.35)]:
    tag='section_'+str(pitch)
    q=p[panel].intersect(box(-77,min(side*172,side*165),a,-47,max(side*172,side*165),b))
    assert q.isValid() and len(q.Solids())==1
    assert abs(round((a-datum)/.2)*.2-(a-datum))<1e-6
    v,t=q.tessellate(.055,.10)
    vt=np.array([i.toTuple()for i in v])
    size=np.ptp(vt,axis=0)
    vt=vt-vt.min(axis=0)+[(256-size[0])/2,(256-size[1])/2,0]
    xyz=vt[np.array(t)].astype('f4')
    e=Counter((tuple(tr[i]),tuple(tr[(i+1)%3]))for tr in xyz for i in range(3))
    assert len(e)==3*len(xyz) and all(e[(j,i)]==1 for i,j in e)
    norm=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    area=np.linalg.norm(norm,axis=1)
    assert min(area)>1.e-10
    blob=bytes(80)+struct.pack('<I',len(t))+b''.join(struct.pack('<12fH',*n,*v.flatten(),0)for n,v in zip(norm/area[:,None],xyz))
    out.writestr(zipfile.ZipInfo(tag+'.stl',(2026,1,1,0,0,0)),blob,compress_type=8)
    mm.append(dict(id=tag,panel=panel,crop_z=txt((a,b)),pitch_mm=pitch,low_z=z,high_z=z+pitch,offset_layers=round((a-datum)/.2),size_mm=txt(size),volume_mm3=round(q.Volume(),4),sha256=hashlib.sha256(blob).hexdigest(),release=0))
save('sections',mm)
print([i['size_mm'] for i in mm])

