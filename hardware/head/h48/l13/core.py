"""Digital comparison, no release. Editable shop geometries and catalog clearance gauges."""
from pathlib import Path
import sys
D13=Path(__file__).resolve().parent
sys.path.insert(0,str(D13.parent/'l12'))
from stay import *
DOUT=D13/'results'
cq.Shape._bool_op.__defaults__=(False,)
def source():
    p,ms=load_head()
    body,_=parked(p)
    ms.update({r['id']:float(r['g'])for r in rows(OUT/'stays.csv')})
    frames={r['id']:r['frame']for r in rows(HERE.parent/'l8/native/members.csv')}
    roles={}
    for k in body:
        if k=='L_crown_plate' or k.startswith('H12_M3_')or(frames.get(k)=='P'and not k.startswith(('L_','B2_','DV_'))):roles[k]='upper'
        elif k.startswith(('L_6800','B2_fork','B2_keeper','B2_lug','B2_lock_-1','B2_stop','B2_shim','B2_shaft','L_fork','L_lug','L_stub','DV_slide','DV_pitch','D3_')):roles[k]='pitch' if frames[k]=='P' else 'carrier'
        elif k.startswith(('J2_','J3_')) and not k.startswith(('J2_base','J2_socket')):roles[k]='stator' if frames[k]=='F'else 'link'
        else: roles[k]='remove'
    return body,ms,roles
def ring(ro,ri,z,Z,x=0,y=0):
    return cz(ro,z,Z,x,y).cut(cz(ri,z-1,Z+1,x,y))
def down(d,l,x,y,z):
    if d==6:
        q=cz(3,0,l).fuse(cz(5,-6,0)).cut(mount.hexagon(5,3.3).translate((0,0,-6.1)))
    else:q=mount.screw(d,l,(0,0,0),0)
    return q.rotate((0,0,0),(1,0,0),180).translate((x,y,z))
def pattern(radius,count=6,zero=30):
    return [(radius*cos(radians(a)),radius*sin(radians(a)))for a in range(zero,360,360//count)]
def corners(half,x=0,y=0):
    return [(x+half*i,y+half*j)for i in [-1,1]for j in [-1,1]]

def base36(loc):
    hashcheck(loc/'installed.csv','4e8cd04508dbd3688e48d14b34fbe828a74eb1c071c9432ab1129ca24ade765e')
    hashcheck(loc/'Fixed.zip','73d5eba59e4301e372f40cbade239a43be0d7d26586455aa50f1f54d8561a9d6')
    data=rows(loc/'installed.csv')
    with zipfile.ZipFile(loc/'Fixed.zip')as z:
        seq=z.read('assembly.txt').decode().splitlines()
        assert [r['id']for r in data]==seq
        scene=dict(zip(seq,solids(z,'assembly'),strict=True))
    bounds={r['id']:np.fromstring(r['bounds'],sep=' ')for r in data}
    assert len(scene)==2233
    return scene,bounds
def rotated(q,a):
    return q.rotate((0,0,0),(0,0,1),a)
def gen(p):
    # S36 left and right ribs center X62. Face Z865. Hardware envelope only.
    new={}; tools={}; weights={}
    def add(k,q,role,material='steel',grams=None):
        k='U13_'+k
        s=one(q.clean())
        assert k not in new and s.isValid()
        new[k]=(s,role,material)
        weights[k]=grams if grams is not None else s.Volume()*dict(steel=7.85,alu=2.70,PETG=1.27)[material]/1000
    base=box(-76,76,-69,69,865,877.7)
    base=base.cut(box(-30.8,30.8,-90,-13.2,860,880)).cut(cz(13.35,860,880))
    # Through rear slot in bearing casting. Preserve the rear web of the adapter bridge.
    base=base.cut(box(-18,18,25,56,860,880))
    case=box(-42.5,42.5,-42.5,42.5,877.7,899.7).cut(cz(16.5,875,910))
    nose=box(-30,30,-74,-14,835.7,877.7).cut(cz(19.05,834,841.7,0,-44)).cut(cz(4.015,834,867.7,0,-44))
    motor=box(-28.6,28.6,-72.6,-15.4,830.7,835.7).fuse(cz(19.05,835.7,837.3,0,-44))
    shaft=cz(4,837.3,856.7,0,-44).cut(box(-6,6,-40.5,-37,841.7,858))
    motor=motor.fuse(shaft)
    # Rounded case approximation outside the drawing's flange and screw channels.
    can=box(-28.6,28.6,-72.6,-15.4,760.7,830.7)
    for i,(x,y)in enumerate(corners(23.57,y=-44)):
        can=can.cut(cz(4.7,759,832,x,y))
        motor=motor.cut(cz(2.5,829,836,x,y))
        nose=nose.cut(cz(2,835,845.7,x,y))
        add(f'input_{i}',mount.screw(4,12,(x,y,830.7),0),'fixed')
        tools[f'input_{i}']=cz(1.85,738,826.69,x,y)
    motor=motor.fuse(can)
    for i,(x,y) in enumerate(corners(35)):
        base=base.cut(cz(3,864,878,x,y))
        case=case.cut(cz(3.25,875,901,x,y))
        add(f'case_washer_{i}',ring(6,3.2,899.7,901.3,x,y),'fixed')
        add(f'case_{i}',down(6,35,x,y,901.3),'fixed')
        tools[f'case_{i}']=cz(3.1,907.31,1010,x,y)
    for i in [-1,1]:
        case=case.cut(cz(2.5,875,901,39*i,-29*i))
    stage=case.fuse(nose)
    add('HRP85',stage,'fixed','catalog',1340)
    add('iCL57',motor,'fixed','catalog',1000)
    turn=ring(35,16.5,899.7,909.9).cut(cz(26,906.9,911))
    # The thin trigger extension on the outline drawing gets a conservative radial shelf.
    turn=turn.fuse(box(34,53.8,-3,3,900.8,902.8))
    for x in [-31.25,31.25]:turn=turn.cut(cz(2.5,899,912,x,0))
    rotor=p['L_rotor'].fuse(box(-58.5,-32,-54,54,926,930))
    for x,y in pattern(21):
        rotor=rotor.fuse(cz(1.7,926,930,x,y))
    pad=ring(35,17,909.9,926)
    for i,(x,y)in enumerate(pattern(31.25)):
        turn=turn.cut(cz(2,901,911,x,y))
        pad=pad.cut(cz(2.25,909,927,x,y))
        rotor=rotor.cut(cz(2.25,925,931,x,y))
        add(f'output_{i}',down(4,25,x,y,930),'rotating')
        tools[f'output_{i}']=cz(1.9,934.01,1030,x,y)
    add('turn',turn,'rotating','included',0)
    add('pad',pad,'rotating','alu')
    for sign in [-1,1]:
        for y in [-41,-16,16,41]:
            x=62*sign
            base=base.cut(cz(2.8,863,880,x,y))
            nut=box(x-4.5,x+4.5,y-4.5,y+4.5,860.5,863.5).cut(cz(2.5,859,864,x,y))
            tag=f'{sign}_{y}'
            add('tee_'+tag,nut,'fixed')
            add('washer_'+tag,ring(5,2.65,877.7,878.7,x,y),'fixed')
            add('rib_'+tag,down(5,18,x,y,878.7),'fixed')
            tools['rib_'+tag]=cz(2.4,883.71,1025,x,y)
    # Split stationary support with original keeper and sector stops.
    socket=cz(13,865,878).fuse(cz(14.6,878,916)).fuse(cz(13,915.8,927.5)).fuse(cz(14.6,927.5,930.3))
    socket=socket.fuse(box(-30,30,-12.25,12.25,861,865)).cut(cz(8.1,860,932))
    socket=socket.cut(cz(11.5,886.8,929.2)).cut(cz(12,886.8,887.45)).cut(cz(12,928.55,929.2))
    for i,(x,y)in enumerate([(x,y)for x in [-23,23]for y in [-7,7]]):
        base=base.cut(cz(2,864,875,x,y))
        socket=socket.cut(cz(2.25,860,866,x,y))
        add(f'socket_{i}',mount.screw(4,12,(x,y,861),0),'fixed')
        tools[f'socket_{i}']=cz(1.9,782,856.99,x,y)
    for s in [-1,1]:
        add('saddle_'+str(s),socket.intersect(box(-40,40,*sorted([s*.2,s*24]),850,940)),'fixed','alu')
    # Positive neutral support. These stays block yaw.
    for i,(x,y)in enumerate([(52.7*a,50*b) for a,b in corners(1)]):
        rotor=rotor.fuse(box(*sorted([x*.5,x*1.16]),y-9,y+9,926,930))
        rotor=rotor.cut(cz(2.75,925,931,x,y))
        base=base.cut(cz(2.5,868,878,x,y))
        add(f'park_{i}',down(5,60,x,y,930),'park')
        add(f'tube_{i}',ring(6,2.8,877.7,926,x,y),'park','alu')
        tools[f'park_{i}']=cz(2.4,935.01,1020,x,y)
    barrel=ring(155.2,153,894,968)
    for z in [906,930,954]:barrel=barrel.fuse(ring(157.9,155.1,z,z+3))
    for i,(a,b)in enumerate(corners(1)):
        part=barrel.intersect(box(*sorted([.4*a,160*a]),*sorted([.4*b,160*b]),892,969))
        tab=box(39,72,57,68,877.7,897).fuse(box(46,65,66,80,894,897))
        tab=tab.fuse(rotated(box(86,154,-12,12,894,897),52))
        if a<0:tab=tab.mirror('YZ')
        if b<0:tab=tab.mirror('XZ')
        part=part.fuse(tab)
        for j,u in enumerate([43,67]):
            x,y=a*u,b*62
            base=base.cut(cz(2,866.5,878,x,y))
            part=part.cut(cz(2.25,876,899,x,y))
            add(f'cover_{i}_{j}',down(4,25,x,y,897),'fixed')
            tools[f'cover_{i}_{j}']=cz(1.9,901.01,1025,x,y)
        add(f'skin_{i}',part,'fixed','PETG')
    add('bridge',base,'fixed','alu')
    add('platform',rotor,'rotating','alu')
    return new,tools,weights
def build():
    p,m,roles=source()
    new,tools,weights=gen(p)
    rec=[]
    for k,(q,role,material)in new.items():
        rec.append(dict(id=k,group=role,material=material,volume=round(q.Volume(),6),g=round(weights[k],6),bounds=' '.join(f'{x:.6f}'for x in bb(q))))
    emit(DOUT/'new.csv',rec)
    emit(DOUT/'old.csv',[dict(id=k,action=roles[k],g=m[k])for k in p])
    mount.pack(new,DOUT/'core.zip')
    mount.pack({k:(q,'tool','study')for k,q in tools.items()},DOUT/'tools.zip')
    assembled={k:q for k,q in p.items()if roles[k]!='remove'}|{k:a[0]for k,a in new.items()}
    scene=Scene(assembled)
    hits=[]
    for k in new:
        contact=scene.check(assembled[k],{k})
        if contact:print('interference',k,contact)
        hits.append(dict(id=k,hits=len(contact),parts=' '.join(sorted(contact)),mm3=round(sum(contact.values()),6)))
    emit(DOUT/'internal.csv',hits)
    print('count',len(assembled),len(new),len(tools))
    print('added',sum(weights.values()),'replaced',sum(m[k]for k in p if roles[k]=='remove'))
if __name__=='__main__':build()
