"""Four constant-radius safety cups and independent upper ledger."""
from drive import *
posts=[math.degrees(math.atan2(y*116,x*62))for x,y in product((-1,1),repeat=2)]
dots=[0,70,110,151,180,209,250,290]
R=86
def radial(x,y,a):
 c=math.radians(a);return x*math.cos(c)-y*math.sin(c),x*math.sin(c)+y*math.cos(c)
def keeper(V,D,M):
 A={};B=[]
 def add(k,q,stage,side='fixed',basis='Al'):
    q=q.clean()
    assert q.isValid()and len(q.Solids())==1,k
    A[k]=q.Solids()[0];c=q.Center()
    B.append(dict(id=k,stage=stage,mode=side,basis=basis,g=vol(q)*dict(Al=.0027,steel=.00785)[basis],x=c.x,y=c.y,z=c.z,box=brief(q),release=0))
 w=D['foot']
 for j,a in enumerate(posts):
    root=box(93,115,-10,10,873,883).fuse(box(99.8,114,-10,10,883,953),box(92.5,114,-10,10,953,959.5),box(100.5,114,-10,10,959.5,967.5))
    # Core relief with 3.5 mm webs and two closed ends
    root=root.cut(box(103.3,110.5,-12,12,892,945))
    up=box(92.5,114,-10,10,967.5,976.0)
    for i,u in enumerate((98,109)):
        x,y=radial(u,0,a)
        w=bore(bore(w,x,y,864,874,2.75),x,y,864,870.4,4.75)
        root=bore(root,u,0,872,886,2.5)
        add('tiefoot_%d_%d'%(j,i),cap(0,0,0,2.5,5,14,4,4.38).rotate((0,0,0),(1,0,0),180).translate((x,y,870.4)),0,'fixed','steel')
    for i,v in enumerate((-4.8,4.8)):
        root=bore(root,107,v,954,969,2)
        up=bore(bore(up,107,v,966,977,2.3),107,v,971.5,981,3.95)
        x,y=radial(107,v,a)
        add('lipfix_%d_%d'%(j,i),cap(x,y,971.5,2,4,14,3,3.60),12,'fixed','steel')
    add('column_'+str(j),rz(root,a),0)
    add('lip_'+str(j),rz(up,a),11)
 add('foot',w,0)
 del D['foot'];M[:]=[r for r in M if r['id']!='foot']
 # separate bolt pattern in the upper solid, isolated from the load cap.
 track=ring(81,98.5,960.3,966.7).fuse(ring(81,91,966.7,980.7)).clean()
 crown=V['crown']
 for j,a in enumerate(dots):
    x,y=radial(R,0,a)
    crown=crown.fuse(cz(x,y,980.7,984.7,6.5))
    track=bore(track,x,y,968,982,2)
    crown=crown.cut(cutseat(x,y,984.7))
    add('topflat_'+str(j),flat(x,y,984.48,12),14,'spin','steel')
 add('ledge',track,10,'spin')
 add('roof',crown,13,'spin')
 return A,B
def reference():
 V=unpack('upper')
 D,M=layout(V)
 A,B=keeper(V,D,M)
 Q={k:q for k,q in V.items()if not retire(k)and k!='crown'}
 return Q,D|A,M+B
if __name__=='__main__':
 V,D,M=reference()
 print(len(V),len(D),sum(r['g']for r in M))
 save('carrier-mass',M)
 export('carrier',D);save_cad('carrier',D)
 export('raised-clearance',V|D)
 check(V,D,'carrier-fit')
 print('finished')
