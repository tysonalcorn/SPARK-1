"""Alternative sealed-pack carrier and service envelopes. Digital checks only."""
from bay import *


def B(x,X,y,Y,z,Z):
    return box((x,y,z),(X,Y,Z))


def C(p,axis,r,h):
    return cq.Solid.makeCylinder(r,h,p,axis)


def build():
    parts,meta={},{}
    def put(k,q,m="Al",rho=2.70,stage="swap"):
        parts[k]=single(q.clean())
        meta[k]=(m,rho,stage)
    for s in [-1,1]:
        x=s*28
        arch=B(x-10,x+10,-110,110,239,346).cut(B(x-11,x+11,-98,98,247,338))
        for j in [-60,60]:
            arch=arch.cut(C((x,j,238),(0,0,1),2.5,7))
        pad=B(x-10,x+10,-98,98,247,338).cut(B(x-11,x+11,-95,95,249,336))
        put("arch_"+str(s),arch,"7075 proxy",2.81,"fixed")
        put("liner_"+str(s),pad,"guide proxy",1.1,"fixed")
    pack=B(-108.11,128.11,-77.47,77.47,255,328.66)
    put("A30",pack,"sealed maximum",4.5e6/pack.Volume())
    floor=B(-115,135,-94,94,249,251)
    lid=B(-113,133,-82.5,82.5,333,335)
    for s in [-1,1]:
        def left(x,X,y,Y,z,Z):
            return B(x,X,*sorted([s*y,s*Y]),z,Z)
        lid=lid.fuse(left(-113,133,80.5,82.5,251,334))
        for x in [-113,131]:
            lid=lid.fuse(left(x,x+2,81,94,251,333))
    pull=B(135,141,-94,94,285,320).fuse(B(140,169,-12,12,300,310))
    pull=pull.cut(C((157,0,298),(0,0,1),4.25,14))
    for s in [-1,1]:
        y=45*s
        foot=B(136,154,y-15,y+15,320,355).fuse(B(90,154,y-15,y+15,349,355),B(90,108,y-15,y+15,354,370))
        cap=B(90,108,y-15,y+15,370,377)
        wire=C((88,y,370),(1,0,0),4.5,22)
        foot=foot.cut(wire)
        cap=cap.cut(wire)
        for j in [-10,10]:
            foot=foot.cut(C((99,y+j,360),(0,0,1),2,12))
            cap=cap.cut(C((99,y+j,369),(0,0,1),2.25,9))
            bolt=C((99,y+j,361),(0,0,1),2,16).fuse(C((99,y+j,377),(0,0,1),3.5,4))
            put(f"clampbolt_{s}_{j}",bolt,"M4x16 gauge",7.85)
        pull=pull.fuse(foot)
        put(f"cap_{s}",cap)
    for end,s,x in [("fore",1,135),("rear",-1,-115)]:
        floor=floor.fuse(B(*sorted([x,x-2*s]),-94,94,250,333))
        for y in [-88,88]:
            for z in (263,303):
                a=(s,0,0)
                name=f"{end}_{y}_{z}"
                length=16 if end=="fore" and z==303 else 10
                outer=x+(length-10)*s
                cut=C((x-12*s,y,z),a,2.25,20)
                floor=floor.cut(cut)
                lid=lid.cut(cut)
                pull=pull.cut(cut)
                body=C((outer-s*length,y,z),a,2,length).fuse(C((outer,y,z),a,3.5,4))
                inner=x-9*s
                nut=C((inner,y,z),a,4.1,5).cut(C((inner-s,y,z),a,2,7))
                put("bolt_"+name,body,f"M4x{length} gauge",7.85)
                put("nut_"+name,nut,"M4 locknut gauge",7.85)
    put("floor",floor)

    put("drawbar",pull)
    outer=B(-113,133,-80.5,80.5,251,333)
    # Two top exit hypotheses. No supplier geometry or termination proof.
    liner=outer.cut(pack)
    for side in (-1,1):
        y=45*side
        lid=lid.cut(B(41,67,y-21,y+21,328,336))
        liner=liner.cut(B(41,67,y-21,y+21,328,336))
        bend=cq.Solid.makeTorus(32,4,(86,y,338),(0,1,0)).intersect(B(48,86,y-6,y+6,338,380))
        wire=C((54,y,328.66),(0,0,1),4,9.34).fuse(bend,C((86,y,370),(1,0,0),4,28))
        put("lead_"+str(side),wire,"route only",0)
        length,width,h=(81.3,35.1,15.9)if side==1 else (41.2,20,10)
        put("face_"+str(side),B(114,114+length,y-width/2,y+width/2,370-h/2,370+h/2),"mated reserve",0)
    put("hood",lid)
    put("isolation",liner,"uncompressed pad",.32)
    for s in [-1,1]:
        y=56*s
        put("stop_front_"+str(s),B(135,139,y-7.5,y+7.5,250,281),"elastic stop",1.1,"fixed")
        put("stop_back_"+str(s),B(-118.5,-115,y-7.5,y+7.5,250,281),"elastic stop",1.1,"fixed")
    support=B(45,548,-44,44,228,249).fuse(B(313,548,-98,98,228,249))
    put("support",support,"shop envelope",0,"shop")
    f=B(172,256,-13,13,288,322)
    for z in [290,311]:
        f=f.fuse(B(144,174,-12,12,z,z+9))
    put("fork",f.cut(C((157,0,280),(0,0,1),4.3,50)),"shop fork",0,"shop")
    pin=C((157,0,276),(0,0,1),4,44).fuse(C((157,0,320),(0,0,1),7,4))
    put("pin",pin.cut(C((157,-6,283),(0,1,0),1.6,12)),"shop pin",0,"shop")
    rod=C((157,-4.5,283),(0,1,0),1.5,16).fuse(C((157,-7.5,283),(0,1,0),2.75,3))
    put("keeper",rod,"M3x16 keeper gauge",0,"shop")
    nut=C((157,4.5,283),(0,1,0),3.2,4).cut(C((157,4,283),(0,1,0),1.5,6))
    put("keeper_nut",nut,"M3 locking gauge",0,"shop")
    return parts,meta


def run(src,out):
    out.mkdir(parents=True,exist_ok=False)
    p=load()
    study,ref=input_data(src)
    orig,front,a=assemble(p,study)
    parts,meta=build()
    keys=lambda st:{k:q for k,q in parts.items()if meta[k][2]==st}
    aux,small,trans=[keys(k) for k in ("fixed","swap","shop")]
    stationary={k:v for k,v in a.items()if k!="A60_case"}|aux
    complete=stationary|small
    def scene(d):
        return Scene(d,bounds,set(d)-set(study)-set(front)-set(parts))
    rows=[]
    def hit(scr,stage,k,q):
        hits=scr.hits(q,k)
        rows.append(dict(stage=stage,id=k,conflicts=" ".join(sorted(hits)),count=len(hits),
                         mm3=round(sum(hits.values()),5),release=0))
        if hits:print(stage,k,hits,flush=True)
        return hits
    service={k:v for k,v in complete.items()if k not in LEAF}|trans
    reg=[]
    for k,q in parts.items():
        m,r,s=meta[k]
        v=q.Volume(1.e-7)
        reg.append(dict(id=k,scope=s,spec=m,volume=round(v,5),kg=round(v*r/1e6,7)if r else "",
                        center=" ".join(f"{v:.4f}"for v in q.Center().toTuple()),
                        bounds=" ".join(f"{v:.4f}"for v in extent(q))))
    save(out/"carrier.csv",reg)
    print("carrier kg",sum(r["kg"]or 0 for r in reg if r["scope"]=="swap"),flush=True)
    sc=scene(complete)
    for k,b in (small|aux).items():hit(sc,"seated",k,b)
    # Sweep of the newly supported bridge to its station before opening gates.
    pre=scene({k:v for k,v in complete.items()if k not in LEAF})
    hit(pre,"service dock","slender landing",B(45,650,-44,44,228,249))
    t=scene(service)
    for k,b in trans.items():hit(t,"handoff",k,b)
    omit=["gate_L","gate_R","gatebolt_L","gatebolt_R","stop_front_1","stop_front_-1"]
    base=scene({k:v for k,v in stationary.items()if k not in LEAF+omit}|{"support":trans["support"]})
    for k,q in (small|{k:trans[k]for k in ("pin","keeper","keeper_nut","fork")}).items():
        b=extent(q)
        probe=box(b[:3],b[3:]+np.array([405,0,0]))
        hit(base,"draw bound",k,probe)
    for y in [-60,60]:
        hit(t,"gate bit","gatebolt_"+("L"if y>0 else "R"),C((142.6,y,233.5),(1,0,0),3,155))
        hit(base,"gate removal",str(y),B(136,304,y-12,y+12,228,282))
    kt=scene({k:v for k,v in service.items() if k not in ("keeper","keeper_nut")})
    hit(kt,"keeper tool","stem",C((157,-90,283),(0,1,0),1.5,102))
    hit(kt,"keeper tool","driver",C((157,-90,283),(0,1,0),3,85.5))
    hit(kt,"keeper tool","socket",C((157,4.5,283),(0,1,0),4.25,85.5))
    for y,z,dy,dz in [(45,370,17.55,7.95),(-45,370,10,5)]:
        free=scene({k:v for k,v in service.items()if k not in ("face_1","face_-1")})
        hit(free,"isolated housing straight",str(y),B(114,325,y-dy,y+dy,z-dz,z+dz))
        hit(free,"hypothetical boot plus 3",str(y),B(114,325,y-dy-3,y+dy+3,z-dz-3,z+dz+3))
    no_pin=scene({k:v for k,v in service.items() if k not in ("pin","keeper","keeper_nut")})
    hit(no_pin,"pin entry","stem",C((157,0,276),(0,0,1),4,110))
    hit(no_pin,"pin entry","head",C((157,0,320),(0,0,1),7,70))
    save(out/"transfer.csv",rows)
    local={k:v for k,v in stationary.items()if k in list(aux)+list(front)+["runner_L","runner_R","gate_L","gate_R","gatebolt_L","gatebolt_R"]}
    views={"seated":local|small,"pinned":{k:v for k,v in local.items() if k not in LEAF}|small|trans,
           "transferred":{k:q.translate((405,0,0))for k,q in (small|trans).items()if k!="support"}|{"support":trans["support"]}}
    write_views(out,"cassette",views)


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
