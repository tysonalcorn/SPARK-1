"""L24 replacement neck components and dimensioned fit witnesses. Nominal sizes in mm."""
from neck import *
def reverse(s,z):return s.rotate((0,0,0),(1,0,0),180).translate((0,0,z))
def build(D):
    P={};w={}
    def add(k,q,mat='Al',g=None,rot=False):
        assert len(q.Solids())==1 and q.isValid(),(k,len(q.Solids()))
        P[k]=q.Solids()[0]
        w[k]=dict(id=k,scope='vehicle rotating'if rot else'vehicle',material=mat,grams=g if g else round(vol(q)*(.0027 if mat=='Al' else .00785),6),bounds=brief(q),release=0)
    # Keep race seats intact. Place a lost-race travel limiter above the race.
    a=D['inner_clamp'].cut(ring(37.9,45,974.8,982)).fuse(ring(41.8,44.30,972.9,974.8)).clean()
    b=D['outer_clamp'].fuse(ring(39.4,46,976,978.7),ring(43.6,47.6,978.6,979.70)).clean()
    add('inner_clamp',a,rot=True);add('outer_clamp',b)
    q=D['crown']
    q=q.fuse(ring(43,48.1,980.7,984.7)).clean()
    add('crown',q,rot=True)
    # Press-on option. Metallic shaft runs through the IP00 magnet. No press or adhesive analysis credit.
    seat=drill(ring(23.2,66,873,879),59,872,880,2.35,6,30)
    case=ring(47.08,50.5,879,954.2).fuse(ring(50.5,66,879,885)).fuse(D['housing'].intersect(cz(0,0,954.2,975,56))).clean()
    case=drill(case,59,878,886,2.35,6,30).cut(box(40,61,-16,16,904,926))
    add('housing',case)
    for i,(x,y)in enumerate(station(59,6,30)):add('case_M4_'+str(i),cap(x,y,885,2,4,18,3,3.55),'steel')
    add('TBM2G09413A',D['TBM2G09413A'].translate((0,0,16.5)),'reserve',510)
    P0=D['Y_plate']
    coil=drill(ring(21.5,43,879,900),39.25,878,902,2.2,3,60)
    for i,(x,y)in enumerate(station(39.25,3,0)):
        seat=bore(seat,x,y,872,880,2.25)
        coil=bore(coil,x,y,878,887,2)
        P0=bore(P0,x,y,864,874,5.5)
        add('K24_brake_M4_'+str(i),reverse(cap(x,-y,0,2,4,12,3,3.55),873),'steel')
    x,y=next(station(30,1,30));seat=bore(seat,x,y,872,881,4.5)
    add('Y_plate',P0);add('K24_backplate',seat);add('K24_SL09_body',coil,'catalog bound',530)
    # 13 mm active hub and maximum reserve for outside portion. Diameter of projection is a clearance gauge.
    h=ring(20,21.5,894,900).fuse(ring(20,33,900,907)).clean()
    add('K24_SL09_hub',h,'steel gauge',rot=True)
    # The press journal is entered from the bottom. Relief below it admits the bore.
    spool=ring(17,19.90,878,894).fuse(ring(17,20,894,907),ring(17,23.44,907,959.2),D['rotor'].intersect(cz(0,0,959.2,973,43))).clean()
    driver=ring(17,19.9,874,878).fuse(cz(0,0,788,878,6.3),rz(box(-18,18,-4,4,874,878),45)).clean()
    for i,a in enumerate([32,58,212,238]):
        x,y=next(station(18.45,1,a))
        driver=bore(driver,x,y,873,879,1.11)
        spool=bore(spool,x,y,877,887,1)
        add('K24_bridge_M2_'+str(i),reverse(cap(x,-y,0,1,2,10,1.5,1.9),874),'steel',rot=True)
    add('rotor',spool,'steel',rot=True)
    add('rotary_driver',driver,rot=True)
    G={k:v.translate((0,0,16.5))if k.startswith('motor')else v for k,v in read('rotary').items()}
    G['SL09_exit']=cz(30*math.cos(math.pi/6),15,840,879,3.25)
    G['SL09_hub_full_OD_bound']=ring(33,43,900,907)
    return P,w,G
def examine(label,N,A,tab):
    obs=dict(A)
    for k,q in N.items():
        for j,b in obs.items():
            if not overlap(bb(q),bb(b)):continue
            v=vol(q.intersect(b))
            if v>1e-4:print(label,k,j,'%.6f'%v)
            tab.append(dict(stage=label,id=k,other=j,mm3=v,release=0))
        obs[k]=q
if __name__=='__main__':
    D=unpack('L23-draft')
    N,W,G=build(D)
    save('core24',list(W.values()));export('core24',N);save_cad('core24',N);save_cad('route24',G)
    J=unpack('shield')
    old=lambda k:k.startswith(('driver_M3','J23_'))or k in N
    A={k:v for k,v in D.items()if not old(k)}
    rows=[];examine('joint',N|J,A,rows);X=A|N|J
    export('joint',X)
    print('joint',len(X))
    examine('gauges',G,X,rows)
    B={k:v for k,v in unpack('L23-bench').items()if not k.startswith('J23_')}
    examine('table',J,B|read('rear'),rows)
    export('bench',B|J)
    print('bench',len(B|J))
    save('fits',rows)
    M={r['id']:r for r in csv.DictReader(open('L23-mass.csv'))}
    W|={r['id']:r for r in csv.DictReader(open('shield.csv'))}
    M={k:r for k,r in M.items()if not old(k)}|W
    save('mass',list(M.values()))
    TM={k:r for k,r in M.items() if r['scope']in ('common','bench','workholding')}
    TM['crown']=next(r for r in csv.DictReader(open('L23-mass.csv'))if r['id']=='crown')
    assert set(TM)==set(B|J)
    save('table-mass',list(TM.values()))
    C=[dict(id=k,g=x['grams'],x=X[k].Center().x,y=X[k].Center().y,z=X[k].Center().z,release=0) for k,x in M.items()if x['scope']not in ('bench','workholding')]
    save('centres',C)
    print('mass',len(C),sum(float(w['g'])for w in C))
