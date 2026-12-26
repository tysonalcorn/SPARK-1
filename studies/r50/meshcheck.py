"""Independent dimensional import of the small S46 hot zones and all oriented bodies."""
from interface import *
from collections import Counter
from struct import iter_unpack
import hashlib,math
def mesh(folder,assembly):
    files=zipfile.ZipFile(folder/'oriented.zip')
    tab=rows(folder/'plates.csv')
    assert sorted(files.namelist())==sorted(r['id']+'.stl' for r in tab)
    edges=[];dif=[]
    for r in tab:
        k=r['id'];b=files.read(k+'.stl')
        assert hashlib.sha256(b).hexdigest()==r['mesh_sha256']
        assert len(b)==84+50*int(r['triangles'])
        lines=Counter();points=set()
        for data in iter_unpack('<12fH',b[84:]):
            p,q,t=[data[j:j+3] for j in (3,6,9)]
            points.update((p,q,t));lines.update(((p,q),(q,t),(t,p)))
        assert all(n==1 and lines[y,x]==1 for (x,y),n in lines.items())
        xyz=list(zip(*points))
        assert min(min(v)for v in xyz)>-0.01 and max(max(v)for v in xyz)<256
        assert all(abs((max(v)-min(v))-float(what))<.001 for v,what in zip(xyz,r['mm_xyz'].split(),strict=True))
        cuts=list(map(float,r['xy_minmax_mm'].split()))
        edge=min(*cuts[:2],256-cuts[2],256-cuts[3])-.5
        assert abs(edge-float(r['edge_after_half_mm']))<.0011
        edges.append((edge,k));dif.append((abs(float(r['volume_mm3'])/assembly[k].Volume()-1),k))
        assert r['release']=='0' and r['prime_tower']=='off' and r['tool']=='T0'
    assert max(dif)[0]<.002
    print(folder.name,len(tab),'oriented meshes, min edge after 0.5 mm, worst abs fractional volume error',min(edges),max(dif))
    print('Recorded dry totals g, seconds',round(sum(float(r['total_g'])for r in tab),2),sum(int(r['seconds'])for r in tab))
