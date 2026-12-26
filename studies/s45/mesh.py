# SPDX-License-Identifier: MIT
"""Use exact shape partitions from L22. Only the one exclusion solid and unattached extra cable reservations stay out of both illustrations."""
from common import *
import numpy as np,pickle,sys
D=load((out/'joint.zip').read_bytes())
A=S();m=read(A.read(r+'L22-visibility.csv'))
wheel={x['id']:x['hex'] for x in read(Path('wheels/render.csv').read_bytes())}
F=load(A.read(r+'finish.zip'))
tag={}
for d in m:
    tag.setdefault(d['root'],[]).append((d['finish_region'],int(d['removable']),d['shader']))
def palette(k):
    if k in wheel:return 0,'+'+wheel[k]
    if k=='S45_keel':return 1,'+keel'
    if k.startswith('S45_insert'):return 0,'+96A6B0'
    if k=='1711-S45_perch':return 0,'+192C4A'
    if k.startswith('S45_M4'):return 1,'+20355A'
    if k.startswith('G28_E_'):return 0,'+34485B' if 'gauge' in k else '+96A6B0'
    if k in ['G28_F_yoke','G28_U_channel']:return 0,'+152D50'
    if k=='V25_dist_shell':return 1,'+203E5E'
    if k in ('G44_cuff','G44_cuff_line','G44_cuff_trim'):return 1,dict(G44_cuff='+152D50',G44_cuff_line='+FA6919',G44_cuff_trim='+F4E9D6')[k]
    if k=='G44_body':return 0,'+20355A'
    if k=='G44_cheek':return 1,'+cheek'
    if k in ('G44_hi','G44_lo'):return 0,'+203040'
    if k=='G44_USB_grip':return 0,'+F36B1E'
    if k.startswith('G44_'):return 0,'+96A6B0'
    raise ValueError(k)
rows=[];bodies=[];chunks=0
f=open('../../work/scene.bin','wb')
for k,q in D.items():
    b=bbox(q);a=k=='1654-D24_exclusion'
    if a:
        bodies.append([k,'excluded','',round(q.Volume(),6),*b]);continue
    seq=tag.get(k)
    if not seq:seq=[(k,*palette(k))]
    bodies.append([k,'study',seq[0][1],round(q.Volume(),6),*[round(i,6) for i in b]])
    for region,cover,s in seq:
        if '_U2_' in k and k.startswith(('994-','995-','1446-','1447-')):s='+ledge'
        elif k=='1101-TR_pan':s='+pan'
        elif k=='1859-H27_key':s='+192C4A'
        elif k=='1858-H27_nest':s='+F4E9D5'
        src=F[region] if region!=k else q
        pts,fac=src.tessellate(.08,.10)
        assert len(fac)
        rows.append([k,region,cover,s,len(fac)])
        pickle.dump((cover,s,np.array([p.toTuple() for p in pts],'f'),np.array(fac,'i')),f,protocol=4)
        chunks+=1
f.close()
wr('render','body region removable finish triangles',rows)
wr('index','id view removable mm3 x0 y0 z0 x1 y1 z1',bodies)
print('count physical representations',len(bodies)-1,'regions',chunks,'triangles',sum(i[-1] for i in rows))
p=np.array([i[-6:] for i in bodies if i[1]!='excluded'])
print('XYZ bounds',p[:,:3].min(0),p[:,3:].max(0),'XYZ dimensions',p[:,3:].max(0)-p[:,:3].min(0))
