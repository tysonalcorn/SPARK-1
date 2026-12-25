"""Reconstruct the parked low A30 study from pin-checked native records. Offline only."""
import sys,zipfile,hashlib,csv,io
from pathlib import Path
from collections import Counter
from math import pi,cos,sin,radians,tan,sqrt,hypot,atan2,degrees
import numpy as np
import cadquery as cq
D=Path(__file__).resolve().parent
Q=D/'results'
L10=D.parent/'l10'
sys.path.insert(0,str(L10))
import mount,optic
from mount import rows,emit,bb,box,cx,cy,cz,solids,one
if not __debug__:raise RuntimeError('Keep assertions enabled')


def hashcheck(f,key):
    assert hashlib.sha256(f.read_bytes()).hexdigest()==key,f


def original_frame(k,module):
    if k.startswith('C30_receiver_'):return True
    if module=='03-battery':return k.startswith(('B24_nut_','B24_M5x10_'))
    if k.startswith(('T9_L1_leaf_','T9_rear_'))and k.endswith(('_bolt','_M3')):return False
    if k.startswith(('J24_return','J24_rear'))and k.endswith(('L0','R0','L1','R1')):return False
    if k.startswith(('C30_','K29_','G30_')):return False
    if k.startswith('G25_')and ('_M8_'in k or k.endswith('_cartridge')):return False
    return True


def check_native(items,parts,field):
    mapped={}
    for rec,q in zip(items,parts,strict=True):
        k=rec['id']
        assert k not in mapped and q.isValid()
        assert np.abs(bb(q)-np.fromstring(rec[field],sep=' ')).max()<.001,k
        assert abs(float(rec.get('volume',rec.get('volume_mm3')))-q.Volume(1.e-7))<.002,k
        mapped[k]=q
    return mapped


def study(src,ref):
    hashcheck(src/'Frame.zip','7a97346eeb1e2eb3e9ab9de279bc75ae19d8efa6a1f16b696847984e5729b3d3')
    hashcheck(src/'parts.csv','3c28ba314d1afddc3d2e7e8c4e0564d4002618f3ec522b16bf25b08a4589e7e2')
    hashcheck(ref/'cassette.zip','82694fde8993149f7defb7ff278d94758b27e00ad4fade7dbed8ae5bccdba7ed')
    hashcheck(ref/'carrier.csv','f100ce0e529bed0bdca0f07292bde6c6ece99f4a8230ff6241ba5f0bfc406b3b')
    hashcheck(ref/'transfer.csv','6b52258ad9e7c14d4d7274a1604f4131d1809ae02ba2764aa0152b7d0ed2214b')
    with zipfile.ZipFile(src/'Frame.zip')as z:
        frame=check_native(rows(src/'parts.csv'),solids(z,'Frame'),'bounds_mm')
    views={}
    with zipfile.ZipFile(ref/'cassette.zip')as z:
        reg=list(csv.DictReader(io.StringIO(z.read('cassette.csv').decode())))
        for label in ('seated','pinned','transferred'):
            views[label]=check_native([r for r in reg if r['view']==label],solids(z,label),'bounds')
    stage={r['id']:r['scope']for r in rows(ref/'carrier.csv')}
    fixture={k:q for k,q in views['pinned'].items()if stage.get(k)=='shop'}
    assert len(fixture)==5
    old,new=mount.read()
    modules={r['id']:r['module']for r in rows(D.parents[3]/'cad/parts.csv')}
    keep={k:q for k,q in old.items()if original_frame(k,modules.get(k))}
    merged=keep|new|frame
    del merged['A60_case']
    for k,q in views['seated'].items():
        if 'trim_'+k in merged:del merged['trim_'+k]
        merged[k]=q
    assert 'A30'in merged and 'portal_L'in merged and len(new)==63
    assert sum(k in merged for k in stage)==39
    meta={r['id']:np.fromstring(r['bounds_mm'],sep=' ')for r in rows(L10.parent/'l8/review/positions.csv')+rows(L10.parent/'l9/cad/register.csv')}
    bounds={k:meta[k]if k in keep and k in meta and k not in views['seated'] and k not in frame else bb(q)for k,q in merged.items()}
    print('Assembled',len(merged),'records. Seated/fork/away',list(map(len,views.values())),flush=True)
    return merged,bounds,fixture,stage,set(new),set(frame)


def overlap(q,t):
    return sum(abs(s.Volume())for s in q.intersect(t).Solids())


class Scene:
    def __init__(self,parts,bounds=None):
        self.p=parts
        self.names=list(parts)
        self.b=np.array([bounds[k]if bounds is not None and k in bounds else bb(v)for k,v in parts.items()])
    def candidates(self,t,margin=.0001):
        a=bb(t)
        mask=np.minimum(self.b[:,3:],a[3:])-np.maximum(self.b[:,:3],a[:3])
        return [self.names[i]for i in np.flatnonzero(np.min(mask,axis=1)>-margin)]
    def check(self,t,omit=(),eps=1e-5):
        return {k:round(vol,7)for k in self.candidates(t,-1.e-6)if k not in omit and (vol:=overlap(self.p[k],t))>eps}


def baseline(parts,bounds):
    light={k:p for k,p in parts.items()if bounds[k][2]<540 and bounds[k][5]>514 and k not in {'LaserF','LaserR'}}
    shot=optic.rays(light,bounds)[0]
    masks=[]
    for d in (300,325,350):
        for a in range(360):
            pt=optic.vec(a)*d+[-8,0]
            data=[]
            for x,_,h in mount.CEN.values():
                v=np.r_[pt-[x,0],0.]
                length=np.linalg.norm(v)
                data.append('near'if length<50 else shot([x,0,h+29.8],v,high=length)[1])
            if '.'not in data:
                masks.append(dict(radius=d,angle=a,x=round(pt[0],4),y=round(pt[1],4),front=data[0],rear=data[1]))
    emit(Q/'shadows.csv',masks)
    print('Shadow classes',Counter((i['radius'],i['front'],i['rear'])for i in masks),flush=True)


def main():
    p,b,f,s,new,frame=study(*map(Path,sys.argv[1:3]))
    emit(Q/'assembly.csv',[dict(id=k,source='L10'if k in new else 'cassette'if k in s else 'portal'if k in frame else 'retained or G35 cover',
                                  bounds=' '.join(f'{v:.4f}'for v in b[k]))for k in p])
    scene=Scene(p,b)
    cases=[]
    for k in sorted(new|{'K10_rail_-1','K10_rail_1'}):
        for h in scene.candidates(p[k]):
            if h==k or h in new and h<k:continue
            v=overlap(p[k],p[h])
            cases.append(dict(part=k,other=h,mm3=round(v,7)))
            if v>1.e-5:print('HIT',k,h,v,flush=True)
    emit(Q/'interfaces.csv',cases)
    baseline(p,b)


if __name__=='__main__':main()
