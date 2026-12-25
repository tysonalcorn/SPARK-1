"""Independent, unloaded workshop comparison only. World mm."""
from pathlib import Path
import sys, zipfile, hashlib
from itertools import product
from math import pi
import numpy as np

D=Path(__file__).resolve().parent
H=D.parents[1]
sys.path.insert(0,str(H/'l9'))
import model as m
from model import cq, cz, box, one, bb, emit, rows, solids
from access import common
if not __debug__: raise RuntimeError('Assertions required')

def bolt5(x,y):
    head=cz(4.66,871.5,874.13)
    recess=m.hexagon(3,2).translate((0,0,872.83))
    return head.fuse(cz(2.5,855.5,871.5)).cut(recess).translate((x,y,0))

def bolt8(x,y):
    stem=cz(4,807.3,832.3)
    head=cz(6.635,799.3,807.3)
    return stem.fuse(head).cut(m.hexagon(6,5).translate((0,0,798.3))).translate((x,y,0))

def fixture():
    # Primary and fallback have separate host rails. No shared fasteners or upright.
    data={}
    def add(k,q,group,ref,old=''):
        data[k]=(one(q.clean()),group,ref,old)
    for s in (-1,1):
        for path,l,r in [('P',32,84),('C',86,128)]:
            strip=box(l,r,-210,210,807.3,820)
            for v in (-191,191):
                strip=strip.cut(cz(5.5,805,822,(l+r)/2,v))
            for t in (-1,1):
                tag=f'{path}_{s}_{t}'
                if path=='P':
                    # Lower M5s enter solid pads from above. M8s enter from below.
                    pad=box(42,82,105,145,820,865)
                    for a in ([62] if t==1 else [52,72]):
                        pad=pad.cut(cz(2.5,847,866,a,125))
                        idx=0 if t==1 else (1 if (a-62)*s<0 else 2)
                        add('A5_'+tag+'_'+str(a),bolt5(s*a,t*125),path,'M5',f'U24_neck{s}_M5x16_{idx}')
                    holes=[(52,114),(72,136)]
                else:
                    # Open towards the center. Capture the exposed 8 mm deck, outside K10.
                    stop=156.6 if t>0 else 172.6
                    pad=box(87.6,112,111,149,820,890)
                    pad=pad.fuse(box(81.2,91,120,144,867.5,874.5),
                                 box(81.2,91,120,144,883.5,890),
                                 box(87.6,106,140,stop+8,870,890),
                                 box(76,106,stop,stop+8,870,890))
                    holes=[(100,120),(100,140)]
                for i,(x,y) in enumerate(holes):
                    # Full-depth clearance and 3mm shear shoulder into a 3.6mm recess.
                    strip=strip.cut(cz(4.5,806,821,x,t*y),cz(6.2,816.4,821,x,t*y))
                    pad=pad.fuse(cz(6,817,820,x,y)).cut(cz(4,816,841,x,y))
                    add('A8_'+tag+'_'+str(i),bolt8(s*x,t*y),path,'M8')
                add('Body_'+tag,m.xyz(pad,s,t),path,'solid' if path=='P' else 'jaw')
            add('Bed_'+path+'_'+str(s),m.xyz(strip,s,1),path,'strip')
    assert len(data)==34
    m.pack({k:(q,g,r)for k,(q,g,r,z)in data.items()},D/'fixture.zip')
    meta=[]
    for k,(q,g,r,z)in data.items():
        meta.append(dict(id=k,system=g,batch=r,bench_replaces=z,model_g=round(q.Volume()*(.0027 if r=='strip'else .00785),4),
                         bounds_mm=' '.join('%.4f'%t for t in bb(q))))
    emit(D/'register.csv',meta)
    print('fixture g',sum(r['model_g']for r in meta))
    with zipfile.ZipFile(D/'fixture.zip')as z:
        return dict(zip(data,solids(z,'parts'),strict=True))

def bench():
    with zipfile.ZipFile(H/'l8/native/C7B.zip')as z:
        p=dict(zip(z.read('installed.txt').decode().splitlines(),solids(z,'installed'),strict=True))
    assert len(p)==801
    for root,archive in [(H/'l9/cad','N9'),(H/'l10/neck','K10')]:
        meta=rows(root/'register.csv')
        with zipfile.ZipFile(root/(archive+'.zip')) as z:
            assert [r['id'] for r in meta]==z.read('parts.txt').decode().splitlines()
            for r,q in zip(meta,solids(z,'parts'),strict=True):
                if r['replaces'].startswith('G2_panel_'):del p[r['replaces']]
                p[r['id']]=q
    assert len(p)==851
    return p

def assess(parts,tools):
    allparts=parts|tools
    bounds={k:bb(q)for k,q in allparts.items()}
    pairs=[]
    paths=[]
    def nearby(q):
        a=bb(q)
        for k,b in bounds.items():
            if min(np.minimum(a[3:],b[3:])-np.maximum(a[:3],b[:3]))>=-.001: yield k
    for k,q in tools.items():
        for h in nearby(q):
            if h in tools and h>=k:continue
            v=common(q,allparts[h])
            pairs.append(dict(id=k,other=h,overlap_mm3=round(v,7)))
            if v>1e-5:print('hit',k,h,v)
    emit(D/'joints.csv',pairs)
    print('pairs',len(pairs),flush=True)
    assert max(r['overlap_mm3']for r in pairs)<1e-5
    def check(name,q,omit=(),expected=()):
        count=0
        hits=[]
        for k in nearby(q):
            if k in omit:continue
            count+=1
            if common(q,allparts[k])>1e-5:hits.append(k)
        paths.append(dict(test=name,checked=count,actual='|'.join(sorted(hits)),
                          expected='|'.join(sorted(expected)),match=int(set(hits)==set(expected))))
        if set(hits)!=set(expected):print('unexpected',paths[-1],flush=True)
    for k,q in tools.items():
        a=bounds[k]
        x,y=(a[0]+a[3])/2,(a[1]+a[4])/2
        if k.startswith('A5'):
            check(k+'_before',cz(4,874.20,959.2,x,y),tuple(i for i in parts if not i.startswith('K10')))
            check(k+'_after',cz(4,874.2,884,x,y),expected=['L_base'])
            check(k+'_withdraw',cz(4.66,871.5,905,x,y),[k]+[i for i in parts if not i.startswith('K10')])
        if k.startswith('A8'):
            check(k+'_driver',cz(8.4,705,799.28,x,y))
            check(k+'_through',cz(4,761,832.3,x,y),[k])
            check(k+'_head',cz(6.635,738,807.3,x,y),[k])
        if k.startswith('Body_C'):
            _,_,s,t=k.split('_')
            s,t=int(s),int(t)
            # Seats with an open lateral insertion need a 3 mm upward movement to clear pilots.
            # Deliberate negative. The jaw must instead be captive on its separate strip.
            check(k+'_cannot_lift',q.translate((0,0,3.2)),[k]+[n for n in tools if n.startswith('A8_C')],['L_base'])
            # Bound the full outward sweep of an entire independent strip by subvolumes.
            # Strip is introduced from the side before securing its host and while separately carried.
            for j,(u,v,z,Z) in enumerate([(111,181,807.3,866),(120,144,867.5,874.5),
                                         (120,144,883.5,890),(111,181,866,890),
                                         (156.6 if t>0 else 172.6,181,870,890)]):
                l=[86,81.2,81.2,87.6,76][j]
                check(k+'_corridor_'+str(j),m.xyz(box(l,325,u,v,z,Z),s,t),[n for n in tools if '_C_' in n])
            for label,d in [('nominal',(0,0,0)),('upper',(0,0,-.6)),('lower',(0,0,.6)),
                            ('end',(0,-t*.72,0)),('side',(-s*.72,0,0))]:
                check(k+'_'+label,q.translate(d),list(tools),[]if label=='nominal'else ['L_base'])
    emit(D/'paths.csv',paths)
    print('paths',len(paths),flush=True)
    assert all(r['match']for r in paths)

if __name__=='__main__':
    tools=fixture()
    parts=bench()
    assess(parts,tools)
