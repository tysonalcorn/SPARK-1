# SPDX-License-Identifier: MIT
"""Reconstruct the S44+L22+S45 skins+G44+G45 option using the actual EE45 comparison."""
from pod import *
import tempfile
def service(m):
    tab=g('S44-body-index','S44')
    labels={cleanup(r['id']):r['owner']for r in tab}
    q={k:t for k,t in m.items()if labels.get(k)not in ('cover','keeper','cassette','protected volume')}
    cover={k:t for k,t in m.items()if labels.get(k)in ('cover','keeper')}
    tray={k:t for k,t in m.items()if labels.get(k)=='cassette' and k not in ('B60_volume','side_liner_-1','side_liner_1')}
    assert len(m)-len(q)==48 and len(tray)==22
    with tempfile.TemporaryDirectory()as root:
        f=Path(root)/'service.step'
        f.write_bytes(package("EE45").read('hardware/electrical/ee45/results/joint/service.step'))
        objects=cq.importers.importStep(str(f)).solids().vals()
    for row,t in zip(ee('joint/new-parts'),objects,strict=True):
        assert all(abs(x-y)<1e-3 for x,y in zip(dims(t),map(float,row['size'].split())))
        tray['N40_'+row['item']]=t
    return q,cover,tray
def check():
    full=shell(platform(body()));d=read_gauge('pod')
    f,c,h=service(full);v=f|c|h|d
    assert len(v)==sum(map(len,(f,c,h,d)))
    save('overview',[dict(id=k,group=kind,bounds=ext(t),mm3=t.Volume()) for kind,o in [('fixed',f),('service',c),('upper',h),('drive',d)] for k,t in o.items()])
    print('bodies',len(v))
    # Also export neutral exact compound with matching order, no supplier drawings.
    cq.Compound.makeCompound(list(v.values())).exportBrep(str(out/'overview.brep'))
    b={k:s for k,s in (f|c|h).items() if dims(s)[2]<300}
    rows=[]
    compare('new-drive',d,b,rows,True)
    compare('late-access',read_gauge('access'),b,rows)
    # G45 adds no objects inside N40 bounds. Replay cover-off withdrawal on changed vehicle.
    work={k:t for k,t in (f|d).items()if dims(t)[2]<=404 and dims(t)[5]>=234}
    compare('EE45-stow',h,work|c,rows,True)
    compare('EE45-case-out',{'N40-seated-axis':box(-100,-84.5,247.5,799,169,144)},work,rows)
    compare('EE45-case-pad2',{'N40-pad2':box(-102,-86.5,245.5,803,173,148)},work,rows)
    # Whole-class negative-control volume instead of assumed wheel spacing or sensor keepouts.
    other={'PAL':zc(0,0,0,270,300)}
    compare('alternate-deck',other,b,rows)
    # Propulsion pack reservation. Separate service alternative. No brackets or leads assumed.
    extents={}
    for x in [-4,14,26,35]:
        extents[str(x)]=box(x-141,-93,36,282,186,99)
    extents['front']=box(-115,-93,36,700,186,99)
    extents['rear']=box(-520,-93,36,687,186,99)
    compare('traction-pack',extents,b|d,rows)
    # Tire radial growth, body clearance above a 6.35mm step. Tab and gearbox cuts unverified.
    extra={}
    for s,tag in [(1,'L'),(-1,'R')]:
        for x in ax:
            a=tag+('aft' if x<0 else 'fore')+'_'
            plain=cy(x,213.5,67.5,70.5,45).cut(cy(x,212,67.5,67.5,49))
            extra[a+'growth']=side(plain,s)
            extra[a+'hub_growth']=side(cy(x,263,67.5,41,3),s)
            extra[a+'prior_case']=side(box(x-63,125.2,5,126,88.3,130),s)
    compare('growth-vs-body',extra,b,rows)
    compare('tread-vs-rig',{k:t for k,t in extra.items()if not k.endswith('case')},d,rows)
    # Check axial mating with all other installed harnesses, including neighbor.
    for name,t in read_gauge('access').items():
        if name.endswith('mate'):
            compare('mate-neighbor',{name:t},{j:q for j,q in d.items() if j.endswith('plug')and j!=name.replace('mate','plug')},rows)
    save('fit',rows)
    log=[]
    for tag,k in product(['flat','tilt'],[0,1,2,3,4]):
        for n,t in d.items():
            if n.startswith('K29')or n.endswith(('rail','bolt')): continue
            axle=-202 if 'aft' in n else 176
            # Compression and local deflection via adverse small rotation about contact.
            t=t.translate((0,0,-k))
            if tag=='tilt':t=t.rotate((axle,236 if n[0]=='L'else -236,0),(axle+1,236 if n[0]=='L' else -236,0),1)
            z=dims(t)[2]
            log.append(dict(condition=tag,down=k,id=n,z_min=z,spare_lip=z-6.35,tire=int(n.endswith('tread'))))
    save('sill_guard',log)
if __name__=='__main__':check()
