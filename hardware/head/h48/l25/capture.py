"""Original section gauges. ZeroErr actuator represented ONLY by rectangular section and hollow bore.
No attachment holes to actuator claimed. Reference hardware retired by exact occurrence."""
from neck import *
def retire(k):
 return k.startswith(('fork','K24_','case_M4_','outer_M3_','inner_M4_'))or k in ('rotary_driver','housing','TBM2G09413A','rotor','inner_clamp','outer_clamp','CRBS808VUU','Y_plate','crown')
def stage(V):
 p=bore(V['Y_plate'],0,0,864,876,45.5);a=V['crown']
 # Upper opposed stops, continuous slinger. Hat enters fixed hoop from below. Original R30 crown fasteners.
 hat=drill(ring(17,41,971.4,975.2).fuse(ring(17,34,975.2,980.7)).clean(),30,971,981,2,6,30)
 crown=a.fuse(ring(44.9,47.9,959.80,980.7)).clean()
 cage=ring(42,61,955,959).fuse(ring(42,43.9,959,977),ring(35,43.9,976.4,979.7)).clean()
 N={};m=[]
 def add(k,q,mat='Al',known=None):
    assert q.isValid() and len(q.Solids())==1,(k,len(q.Solids()))
    N[k]=q.Solids()[0];c=q.Center()
    m.append(dict(id=k,basis=mat,grams=known or vol(q)*(.0027 if mat=='Al'else .00785),x=c.x,y=c.y,z=c.z,bounds=brief(q),release=0))
 for i,(x,y) in enumerate(station(55,4,45)):
    p=bore(p,x,y,864,874,2.8);cage=bore(cage,x,y,954,960,2.8)
    add('post_h%d'%i,ring(2.9,5.5,873,955).translate((x,y,0)))
    add('tie%d'%i,cap(x,y,959,2.5,5,105,4,4.25),'steel')
    add('washer%d'%i,ring(2.65,5,864,865).translate((x,y,0)),'steel')
    add('nut%d'%i,bore(hexagon(x,y,858.8,5.2,8),x,y,858,865,2.5),'steel')
 add('catch',cage);add('yoke',p);add('hat',hat);add('slinger_crown',crown)
 add('80H_V5_braked_envelope',ring(9,40,887.2,971.4),'OEM envelope',1250)
 return N,m
if __name__=='__main__':
 V=unpack('reference');N,M=stage(V)
 export('capture',N);save_cad('capture',N);save('capture-mass',M)
 A={k:q for k,q in V.items()if not retire(k)}
 assert not set(A)&set(N)
 print('retire',len(V)-len(A),'add',len(N),'g',sum(r['grams'] for r in M))
 B={k:bb(q)for k,q in A.items()}
 rows=[]
 def test(k,q,L,exclude=()):
    b=bb(q);n=0;h=[]
    for t,j in B.items():
        if t in exclude or not overlap(b,j):continue
        n+=1;v=vol(q.intersect(A[t]))
        if v>1.e-5:h.append((t,round(v,4)))
    if h:print(L,k,h[:4])
    rows.append(dict(label=L,id=k,against=len(A)-len(exclude),broad_hits=n,clashes=len(h),details=str(h),release=0))
 for k,q in N.items():
    test(k,q,'seated');A[k]=q;B[k]=bb(q)
 save('seat',rows);rows=[]
 G={'FHA17':ring(9,64,877.9,971.4),'BXR14':ring(27.5,83.75,879,904),
    'tails15':ring(9,40,872.2,887.2),'tails19':ring(9,40,868.2,887.2),'through13':cz(0,0,824,1035,6.5),
    'through18':cz(0,0,824,1035,9),'IDC':box(-7,7,-7.3,7.3,886,942),
    'QS1':cz(0,0,812.4,856,11).fuse(cz(0,0,856,864.2,4.95),cz(0,0,852,856,22)),
    'QS1_entry':cz(0,0,650,862,22)}
 for k,q in G.items():test(k,q,'alternative' if k in ('BXR14','FHA17')else'feed',tuple(N) if k in ('BXR14','FHA17')else ())
 for i,(x,y) in enumerate(station(55,4,45)):
    test('nut%d'%i,cz(x,y,690,859,7.5),'below',('tie%d'%i,'nut%d'%i))
    test('tie%d'%i,cz(x,y,959,1090,4.5),'late',('tie%d'%i,))
 save_cad('witnesses',G);save('routes',rows)
 print('done')
