"""Original passive mount and instrument gauges, mm. No device access or commands."""
from stack import *

def stations():
    d={}
    for i in [-1,0,1]:d['N'+str(i+1)]=((194,22*i,478),0,0)
    for sign,l in [(1,'L'),(-1,'R')]:
        d['S'+l]=((-18.5,181*sign,470),90*sign,0)
        d['T'+l]=((9.2,181*sign,470),90*sign,0)
        for end,j in [('F',1),('A',-1)]:
            for y in [174,228]:
                d[end+l+str(y)]=((267*j,y*sign,154),0 if j==1 else 180,65)
    return d

def place(q,pose):
    p,a,e=pose
    return q.rotate((0,0,0),(0,1,0),e).rotate((0,0,0),(0,0,1),a).translate(p)

def bracket(p):
    changes={}
    gauges={}
    def put(k,q,group,spec,rho=0,replaces=''):
        assert k not in changes
        k='J11_'+k
        v=one(q.clean())
        changes[k]=(v,group,replaces)
        gauges[k]=dict(id=k,group=group,replaces=replaces,spec=spec,volume_mm3=round(v.Volume(),5),
                       delta_g=round((v.Volume()-(p[replaces].Volume()if replaces else 0))*rho/1000,5)if rho else '',
                       bounds=' '.join(f'{x:.4f}'for x in bb(v)))
    nodes=stations()
    tools={}
    slots={}
    for k,pose in nodes.items():
        g='3415'if not pose[2]else '3692'
        pcb=box(-2.16,-1.56,-6.858,5.842,-8.89,8.89)
        for i in range(-3,4):pcb=pcb.cut(cx(.51,-3,0,2.54*i,-5.588))
        for j,z in enumerate([-6.35,6.35]):
            pcb=pcb.cut(cx(1.09,-3,0,z,3.302))
            socket=mount.hexagon(1.5,1.25).rotate((0,0,0),(0,1,0),90).translate((-.60,3.302,z))
            screw=cx(1,-7.56,-1.56,z,3.302).fuse(cx(1.9,-1.56,.44,z,3.302)).cut(socket)
            key=f'{k}_fix{j}'
            put(key,place(screw,pose),'M2','M2x6 envelope',7.85)
            tools['J11_'+key]=place(cx(1.1,.44,60,z,3.302),pose)
        put(k+'_pcb',place(pcb,pose),g,'carrier geometry')
        put(k+'_tof',place(box(-1.56,0,-2.45,2.45,-1.25,1.25),pose),g,'optical gauge bundled')
        slots[k]=place(box(-14,-2.16,-6.48,-4.69,-8.25,8.25),pose)
    def relief(q,k):
        pose=nodes[k]
        for z in [-6.35,6.35]:q=q.cut(place(cx(1,-11,0,z,3.302),pose))
        return q.cut(place(box(-15,-1,-7.4,-3.77,-9,9),pose))

    # Front bar. Its two tabs reach under the shelf, outside the central loom slot.
    base=p['Front']
    bar=box(183.84,191.84,-31,31,468,491)
    for i,y in enumerate([-14,14]):
        x=180
        bar=bar.fuse(box(175,191.84,y-4,y+4,491,495)).cut(cz(1.7,490,496,x,y))
        base=base.cut(cz(1.5,494,501,x,y))
        put('shelf'+str(i),mount.screw(3,8,(x,y,491),0),'M3a','M3x8',7.85)
        tools['J11_shelf'+str(i)]=cz(1.7,420,488,x,y)
    for k in ['N0','N1','N2']:bar=relief(bar,k)
    put('N',bar,'support','front bar PA12 estimate',1.03)
    put('shelf',base,'edit','tap check only',2.70,'Front')

    for sign,l in [(1,'L'),(-1,'R')]:
        for mark,panel in [('S','rear'),('T','front')]:
            k=mark+l
            pose=nodes[k]
            face='T8_U0_'+panel+'_'+l
            cover=p[face]
            side=box(-11.94,-2.16,-7.4,6.45,-18,18)
            for j,z in enumerate([-13.5,13.5]):
                side=side.cut(cx(1.7,-13,0,z,0))
                cover=cover.cut(place(cx(1.75,-18,-10,z,0),pose))
                screw=mount.screw(3,16,(-2.16,0,z),-1)
                key=f'{k}_skin{j}'
                put(key,place(screw,pose),'M3b','M3x16',7.85)
                tools['J11_'+key]=place(cx(1.7,.84,50,z,0),pose)
                nut=mount.hexagon(5.5,2.4).rotate((0,0,0),(0,1,0),90).translate((-17.04,0,z)).cut(cx(1.50,-18,-13,z,0))
                put(key+'_nut',place(nut,pose),'M3c','M3 full nut gauge',7.85)
            cover=cover.cut(place(box(-17,-10,-6.85,-4.15,-8.65,8.65),pose))
            put(k,relief(place(side,pose),k),'support','flank pad PA12 estimate',1.03)
            put(k+'_panel',cover,'edit','wire relief and through',1.27,face)
        rail='P9_'+l+'_rail'
        host=p[rail]
        for end,j in [('F',1),('A',-1)]:
            tag=end+l
            pose=nodes[tag+'174']
            u,v=sorted([-9*j*sign,79*j*sign])
            arm=place(box(-10.16,-2.16,u,v,-10,10),pose)
            for y in ['174','228']:arm=relief(arm,tag+y)
            x,X,bolt=(225,269,[230,245])if j==1 else(-269,-176,[-181,-196])
            def lane(low,high):return sorted([sign*low,sign*high])
            arm=arm.fuse(box(x,X,*lane(241,259.5),160,169)).fuse(box(min(bolt)-5,max(bolt)+5,*lane(259.5,263.5),166,178))
            for a,station in enumerate(bolt):
                loc=(station,259.5*sign,173)
                arm=arm.cut(cy(1.7,*lane(258,264),173,station))
                host=host.cut(cy(1.5,*lane(262,270),173,station))
                stud=mount.screw(3,8,(0,0,0),1).rotate((0,0,0),(0,0,1),90*sign).translate(loc)
                key=f'{tag}_rail{a}'
                put(key,stud,'M3a','M3x8',7.85)
                tools['J11_'+key]=cy(1.7,*lane(196.5,256.5),173,station)
            put(tag,arm,'support','edge bracket PA12 estimate',1.03)
        put('P9'+l,host,'edit','two tapped pairs. Verify host material',0,rail)
    return changes,gauges,tools,slots

def merged(p,b):
    with zipfile.ZipFile(Q/'mounts.zip')as z:
        d=check_native(rows(Q/'register.csv'),solids(z,'parts'),'bounds')
    omit={r['replaces']for r in rows(Q/'register.csv')}
    return {k:v for k,v in p.items()if k not in omit}|d,b|{k:bb(v)for k,v in d.items()},d

def main():
    p,b,*_=study(*map(Path,sys.argv[1:3]))
    changes,meta,tools,slots=bracket(p)
    emit(Q/'register.csv',list(meta.values()))
    mount.pack(changes,Q/'mounts.zip')
    p,b,d=merged(p,b)
    print('New',len(d),'assembly',len(p))
    scene=Scene(p,b)
    rec=[]
    for lab,pool in [('part',d),('driver',tools),('lead',slots)]:
        for k,q in pool.items():
            hits=scene.check(q,{k})
            others=[x for x in scene.candidates(q)if x!=k]
            rec.append(dict(test=lab,id=k,candidates=len(others),hits=len(hits),obstacles=' '.join(sorted(hits)),mm3=round(sum(hits.values()),6)))
            if hits:print(lab,k,hits)
    emit(Q/'fit.csv',rec)
    print(Counter(x['group']for x in meta.values()),sum(x['delta_g']or 0 for x in meta.values())+7.5)

if __name__=='__main__':main()
