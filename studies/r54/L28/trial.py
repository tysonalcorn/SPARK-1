"""L28 top-entry rotor, body-bolted brake and through-bearing drive.
Dimensions mm. Commercial internals are sectional installation gauges.
"""
from anchor import *
def retire(k):return k in [r['id']for r in rows('seat-remove')] or k=='Y_plate'
def layout(V):
 D={};M=[]
 def add(k,q,stage,side='fixed',basis='Al',charge=None):
    q=q.clean()
    assert q.isValid()and len(q.Solids())==1,k
    g=charge if charge is not None else vol(q)*dict(Al=.0027,steel=.00785)[basis]
    D[k]=q.Solids()[0];c=q.Center()
    M.append(dict(id=k,stage=stage,mode=side,basis=basis,g=g,x=c.x,y=c.y,z=c.z,box=brief(q),release=0))
 def sc(k,x,y,z,n,L,stage,side='fixed',down=False):
    q=cap(0,0,0,n/2,n,L,{3:2.5,4:3,5:4,6:5}[n],{3:2.78,4:3.6,5:4.38,6:5.12}[n])
    if down:q=q.rotate((0,0,0),(1,0,0),180)
    add(k,q.translate((x,y,z)),stage,side,'steel')
 # dedicated replacement of Y plate, guide/plate bores. Through tools from below before chassis fit.
 y=V['Y_plate'].fuse(ring(43,55,873,875))
 y=drill(drill(y,59,864,874,2.3,6,30),59,864,869.5,4,6,30)
 # rear brake pattern. Keep driver openings apart from through anchors.
 y=drill(drill(y,50,864,876,2.8,3,0),50,864,870,4.8,3,0)
 add('foot',y,0)
 b=drill(ring(31.5,54,875,897.4),50,874,885,2.5,3,0)
 add('mayr_body',b,1,'fixed','Cobot100 full mass incl rotor',810)
 for i,(x,h)in enumerate(station(50,3,0)):sc('br_M5_'+str(i),x,h,870,5,12,1,down=True)
 # Simplified rotor land at l2; no friction geometry credit
 add('mayr_disk',drill(ring(23.5,31.5,890.15,891.65),27,889,893,1.7,10,0),1,'spin','included in mayr_body',0)
 # Through ring sleeve. Open at top. R59 threaded base, cable windows to the sides.
 p=ring(55.6,71,873,900).fuse(ring(57.58,71,900,934.7))
 p=drill(p,59,872,884.5,2,6,30)
 p=drill(p,65,921.7,935,2,8,0)
 for a in (90,270):
    p=p.cut(rz(box(52,74,-9,9,879,895),a))
 for a in (22.5,202.5):
    p=p.cut(rz(box(52,74,-8,8,924,938),a))
 # weight reduction, 8 pockets in shell OD. Never cut the wire exits
 for i in range(8):
    a=45*i
    if i in (2,6):continue
    p=p.cut(rz(box(63,75,-12,12,881,918),a))
 add('case',p,2)
 for i,(x,h)in enumerate(station(59,6,30)):sc('foot_M4_'+str(i),x,h,869.5,4,14,2,down=True)
 # True motor outer envelope and through bore. R37 is a schematic magnetic split only.
 add('armature',ring(37,57.52,899.4,930.19).fuse(ring(37,56.885,930.19,933.49)),3,'fixed','TBM2G11513A complete incl field',838)
 add('field',ring(28.76,36.98,906.4,928.07),4,'spin','included in armature',0)
 q=ring(16,30.65,891.65,901.15).fuse(ring(16,28.70,901.15,938.5),ring(16,26.95,938.5,960))
 q=drill(q,27,890,901.10,1.5,10,0)
 # use 8 mm lower screws. 6.5 gross thread.
 q=drill(q,21.5,946,961,2,6,0)
 add('through_hub',q,4,'spin')
 for i,(x,h)in enumerate(station(27,10,0)):sc('disk_M3_'+str(i),x,h,890.15,3,8,5,'spin',True)
 # spacer for stationary race, machined mounting shoulder
 c=ring(45,71,934.7,944.5).fuse(ring(47,61,944.5,945))
 c=drill(drill(c,65,934,945,2.3,8,0),65,940,945,4.1,8,0)
 c=drill(c,52.5,934,946,2.5,8,22.5)
 add('shelf',c,6)
 for i,(x,h)in enumerate(station(65,8,0)):sc('shelf_M4_'+str(i),x,h,940,4,16,6)
 w=drill(drill(drill(ring(27.5,60,945,960),32.5,944,961,2.5,8,22.5),52.5,944,961,2.75,8,22.5),52.5,954.6,961,4.75,8,22.5)
 add('CRBF5515ATUU',w,7,'race','IKO full',960)
 for i,(x,h)in enumerate(station(52.5,8,22.5)):sc('outer_M5_'+str(i),x,h,954.6,5,18,7)
 # Primary cap. Bolt inner race to carrier and hub. Engage at original pitch circle only on the secondary cap.
 u=ring(16,37.5,960,961).fuse(ring(16,53,961,969.4))
 u=drill(drill(u,32.5,959,970,2.75,8,22.5),32.5,964,970,4.75,8,22.5)
 u=drill(drill(u,21.5,959,970,2.3,6,0),21.5,965,970,4.05,6,0)
 u=drill(u,46,960,970,2,8,0)
 add('hub_cap',u,8,'spin')
 for i,(x,h)in enumerate(station(32.5,8,22.5)):sc('inner_M5_'+str(i),x,h,964,5,16,8,'spin')
 for i,(x,h)in enumerate(station(21.5,6,0)):sc('hub_M4_'+str(i),x,h,965,4,16,8,'spin')
 u=drill(ring(17.8,53,969.4,980.7),30,968,982,2,6,30)
 u=drill(drill(u,46,968,982,2.3,8,0),46,976,982,4.1,8,0)
 add('top',u,9,'spin')
 for i,(x,h)in enumerate(station(46,8)):sc('top_M4_'+str(i),x,h,976,4,14,9,'spin')
 return D,M
def check(V,D,n):
 R=[]
 for k,q in D.items():
    audit(R,'fit',k,q,V);V[k]=q
 save(n,R)
if __name__=='__main__':
 V=unpack('upper')
 R={r['id']for r in rows('seat-remove')}|{'Y_plate'}
 assert len(R)==43 and R<=V.keys()
 D,M=layout(V)
 save('drive-weight',M);export('drive',D);save_cad('drive',D)
 print(len(D),sum(float(r['g'])for r in M))
 check({k:q for k,q in V.items()if k not in R},D,'drive-fit')
