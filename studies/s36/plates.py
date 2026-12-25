"""Geometry only. No support generation, printer configuration or G-code."""
from readback import *
import struct
from collections import Counter
from hashlib import sha256
edits={r['id'] for r in read(D/'sequence.csv')if r['action']=='retire'}
plate=[]
for r in read(D.parents[2]/'print/index.csv'):
    k=r['id']
    same=k in body and k not in edits
    plate.append(dict(id=k,source=r['archive']+'/'+r['member'],qty_if_adopted=r['qty']if same else 'withdrawn',
        status='retained geometry only' if same else 'replaced or absent',up=r['up'],plastic=r['material'],finish=r['color'],
        bed_x=r['x_mm'],bed_y=r['y_mm'],height=r['z_mm'],brim8_edge=r['mesh_edge_less_8mm'],hash=r['plate_sha256'],release=0))
with zipfile.ZipFile(D/'skin.zip','w')as a:
    for k in ['S36_apron','J11_SL_panel','J11_SR_panel','J11_TL_panel','J11_TR_panel']:
        q=body[k].rotate((0,0,0),(1,0,0),90)
        v,t=q.tessellate(.055,.10)
        vertices=np.array([x.toTuple()for x in v])
        x,y,z=spans=np.ptp(vertices,axis=0)
        vertices=vertices-vertices.min(axis=0)+[(256-x)*.5,(256-y)*.5,0]
        triangles=vertices[np.asarray(t)].astype('f4')
        normals=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
        norms=np.linalg.norm(normals,axis=1)
        assert np.min(norms)>1e-10
        signed=float(np.sum(np.einsum('ij,ij->i',normals.astype(float),triangles[:,0]))/6.)
        assert abs(signed/q.Volume()-1)<.005
        edge=Counter((tuple(face[j]),tuple(face[(j+1)%3]))for face in triangles for j in range(3))
        print(k,x,y,z,len(t),min(norms),signed,flush=True)
        assert len(edge)==3*len(triangles)and all(edge[(b,a)]==1 for a,b in edge)
        blob=bytes(80)+struct.pack('<I',len(t))+b''.join(struct.pack('<12fH',*n,*v.flatten(),0)for n,v in zip(normals/norms[:,None],triangles))
        a.writestr(zipfile.ZipInfo(k+'.stl',(2026,1,1,0,0,0)),blob,compress_type=8)
        plate.append(dict(id=k,source='skin.zip/'+k+'.stl',qty_if_adopted=1,status='mesh only, support HOLD',up='+Y',plastic='PETG Pro study',finish='ivory',
        bed_x=round(x,3),bed_y=round(y,3),height=round(z,3),brim8_edge=round((256-max(x,y))/2-8,3),hash=sha256(blob).hexdigest(),release=0))
save('skin',plate)
