"""L9 parked changes relative to L8. Original offline inspection CAD, mm."""
from pathlib import Path
from math import sqrt
import io
import zipfile
import sys
import cadquery as cq
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'l8'))
from review import bb, rows, emit, solids, load
cq.Shape._bool_op.__defaults__=(False,)
if not __debug__:
    raise RuntimeError('Keep assertions enabled')


def box(x,X,y,Y,z,Z):
    return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))


def cx(r,x,X,z,y=140):
    return cq.Solid.makeCylinder(r,X-x,(x,y,z),(1,0,0))


def cy(r,y,Y,z,x=49):
    return cq.Solid.makeCylinder(r,Y-y,(x,y,z),(0,1,0))


def cz(r,z,Z,x=0,y=0):
    return cq.Solid.makeCylinder(r,Z-z,(x,y,z))


def hexagon(w,h):
    return cq.Workplane('XY').polygon(6,2*w/sqrt(3)).extrude(h).val()


def xyz(q,s,t):
    if s<0:
        q=q.mirror('YZ')
    if t<0:
        q=q.mirror('XZ')
    return q


def one(q):
    u=q.Solids()
    assert len(u)==1 and u[0].isValid() and u[0].Volume()>0, (len(u),[i.Volume()for i in u])
    return u[0]


def captive(z):
    recess=hexagon(2.5,1.8).rotate((0,0,0),(0,1,0),90).translate((35.7,140,z))
    return cx(1.5,18,34,z).fuse(cx(2.75,34,37,z)).cut(recess)


def pin(z):
    return cy(.8,133,146,z).fuse(cy(1.50,132.3,133,z),cy(1.50,146,146.7,z))


def shutter(old):
    # Transform individual quadrants into +X,+Y to preserve the original handed seams.
    fixed=old.cut(box(26,180,119,180,890,974))
    door=old.intersect(box(26.8,180,119.8,180,890,973.2))
    # Return behind three straight splits. Keep radial sliding space under the inner skin.
    lip=cz(153,896.9,975.3).cut(cz(151,896,976))
    lip=lip.intersect(box(23,111,116.6,160,896.9,975.3))
    lip=lip.cut(box(30.5,115,122.2,163,896,970.6))
    lands=cz(154.6,896.9,975.3).cut(cz(151.7,896,976))
    lands=lands.intersect(box(23,111,116.6,160,896.9,975.3))
    lands=lands.cut(box(25.65,115,118.65,163,896,974.35))
    fixed=fixed.fuse(lands,lip)
    for z in (908,950):
        anchor=box(14,26,133,155,z-5.6,z+5.6).intersect(cz(154.7,z-6,z+6))
        anchor=anchor.fuse(cx(5.2,25,26.8,z))
        fixed=fixed.fuse(anchor).cut(cx(2.3,20.7,28,z),cx(1.95,16.5,26.9,z))
        # Counterbore, clearance drill and transverse formed rivets keep both fasteners in the door.
        boss=box(26.8,54,133,155,z-5.6,z+5.6).intersect(cz(154.7,z-6,z+6))
        boss=boss.cut(box(26,31.7,146.5,160,z-6,z+6))
        door=door.fuse(boss).cut(cx(1.95,25,35,z),cx(3.55,34,140,z))
        for u in (z-2.85,z+2.85):
            door=door.cut(cy(.90,130,158,u),cy(1.9,146,158,u))
    return one(fixed.clean()),one(door.clean())


def station(size):
    # Conservative head gauges. The M8 washer relief needs a controlled drawing.
    if size==8:
        washer=cz(7.5,883,884.6).cut(cz(4.25,882,885),cq.Solid.makeCone(4.25,4.95,.70,(0,0,883.9)))
        q=cz(4,866.6,884.6).fuse(cz(7,884.6,889)).cut(hexagon(5,3.6).translate((0,0,886.2)))
        return one(q),one(washer)
    return one(cz(2.5,867,883).fuse(cz(4.25,883,888)).cut(hexagon(4,3.2).translate((0,0,885)))),None

def delta(allparts):
    out={}
    def add(name,q,material,replace=''):
        out[name]=(one(q),material,replace)
    for s,t in [(1,1),(-1,-1),(-1,1),(1,-1)]:
        k=f'{s}_{t}'
        source='G2_panel_'+k
        fixed,door=shutter(xyz(allparts[source][0],s,t))
        add('N9_fixed_'+k,xyz(fixed,s,t),'PETG',source)
        add('N9_door_'+k,xyz(door,s,t),'PETG')
        for z in (908,950):
            j=k+'_'+str(z)
            insert=cx(2.3,20.7,26.4,z).cut(cx(1.5,20,27,z))
            add('N9_insert_'+j,xyz(insert,s,t),'brass')
            add('N9_cap_'+j,xyz(captive(z),s,t),'steel')
            for a in (-1,1):
                add('N9_rivet_'+j+'_'+str(a),xyz(pin(z+a*2.85),s,t),'aluminium')
        for size,suffix,x in [(8,'_M8x18',62),(5,'_backup_M5x16',49)]:
            original=f'U24_neck{s}{t}'+suffix
            v=(x*s,138 if t>0 else -136,0)
            q,w=station(size)
            add('N9_M'+str(size)+'_'+k,q.translate(v),'steel',original)
            if w:
                add('N9_shim_'+k,w.translate(v),'steel')
        print('sector',k,'fixed and removable volumes',round(fixed.Volume()),round(door.Volume()),flush=True)
    return out


def pack(out,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    stream=io.BytesIO()
    cq.Compound.makeCompound([q for q,m,r in out.values()]).exportBrep(stream)
    with zipfile.ZipFile(path,'w') as z:
        for n,v in [('parts.brep',stream.getvalue()),('parts.txt',('\n'.join(out)+'\n').encode())]:
            z.writestr(zipfile.ZipInfo(n),v,compress_type=8)
    with zipfile.ZipFile(path) as z:
        checks=solids(z,'parts')
        assert len(checks)==len(out)
        for (q,m,r),test in zip(out.values(),checks,strict=True):
            assert test.isValid() and abs(test.Volume()-q.Volume())<.001
            assert abs(bb(q)-bb(test)).max()<.001


def build(dest):
    a,b,_=load()
    data=delta(a|b)
    assert len(data)==52
    pack(data,dest/'N9.zip')
    records=[]
    densities={'steel':7.85,'PETG':1.27,'brass':8.5,'aluminium':2.7}
    for k,(q,m,r) in data.items():
        volume=q.Volume()
        grams=volume*densities[m]*.001
        debit=float(b[r][1]['gram']) if r in b else (a[r][0].Volume()*.00785 if r in a else 0)
        records.append(dict(id=k,replaces=r,owner='frame' if k.startswith(('N9_M','N9_shim')) else 'head',
                            material=m,mm3=round(volume,6),g=round(grams,6),prior_g=round(debit,6),
                            change_g=round(grams-debit,6),bounds_mm=' '.join('%.5f'%x for x in bb(q))))
    emit(dest/'register.csv',records)
    for group in ['head','frame']:
        print(group,'change g',round(sum(r['change_g'] for r in records if r['owner']==group),5))


def staged(dest):
    a,b,_=load()
    sources=a|b
    records=rows(dest/'register.csv')
    with zipfile.ZipFile(dest/'N9.zip') as z:
        assert [r['id'] for r in records]==z.read('parts.txt').decode().splitlines()
        replacement={r['id']:q for r,q in zip(records,solids(z,'parts'),strict=True)}
    gone={r['replaces']for r in records if r['replaces']}
    assert gone<=sources.keys() and len(gone)==12 and len(replacement)==52
    keep={k:q for k,(q,r) in sources.items() if k not in gone}
    assert len(keep|replacement)==2098
    return keep,replacement


if __name__=='__main__':
    build(Path(sys.argv[1]))
