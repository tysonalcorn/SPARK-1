"""Stationary prototype. CAD in mm. No motor or energized adjustment."""
from measures import *
def test(q,V,skip=()):
 b=bb(q);near=0;h=[]
 for k,t in V.items():
    if k in skip or not overlap(b,bb(t)):continue
    near+=1;v=vol(q.intersect(t))
    if v>.00001:h.append((k,round(v,6)))
 return near,h
def audit(a,n,k,q,V,skip=()):
 near,h=test(q,V,skip)
 if h:print(n,k,h[:3])
 a.append(dict(stage=n,part=k,possible=len(V)-len(skip),near=near,blocks=len(h),against=str(h),release=0))
def old(k):return k in ['grid','crown'] or k.startswith(('site_M6_','bench_M6'))
def washer(x,y,z,R,r,t):return ring(r,R,z,z+t).translate((x,y,0))
def hardware(T):
 D={};M=[];W=[]
 def add(k,q,metal='Al',kind='stationary'):
    q=q.clean()
    assert q.isValid() and len(q.Solids())==1,k
    D[k]=q.Solids()[0];g=vol(q)*dict(Al=.0027,steel=.00785)[metal];c=q.Center()
    M.append(dict(id=k,group=kind,basis=metal,g=g,x=c.x,y=c.y,z=c.z,bounds=brief(q),release=0))
 def joint(k,x,y,bottom,top,L,t):
    if t==6:R,h,af,w,u,H,ac=5.11,6,5,6,1.6,6,10
    else:R,h,af,w,u,H,ac=6.61,8,6,8,1.6,8,13
    kind='stationary'if t==6 else 'external'
    add(k+'Wtop',washer(x,y,top,w,t/2+.22,u),'steel',kind)
    add(k+'Wlo',washer(x,y,bottom-u,w,t/2+.22,u),'steel',kind)
    add(k+'nut',bore(hexagon(x,y,bottom-u-H,H,ac),x,y,bottom-u-H-1,bottom+1,t/2),'steel',kind)
    add(k+'screw',cap(x,y,top+u,t/2,h,L,af,R),'steel',kind)
    W.append(dict(id=k,nominal=t,tool=af,counterhold=ac,x=x,y=y,z_lower=bottom-u-H,z_upper=top+u+h,length=L,projection=L-2*u-(top-bottom)-H,release=0))
 C=T['crown']
 for i,(mode,py,px) in enumerate([('neck',112.5,62.5),('direct',76,78)]):
    for e in [-1,1]:
        y=e*py;slot=str(i)+('A'if e==1 else 'B')
        rail=box(-200,200,y-16,y+16,849,865)
        for u in [-1,1]:
            key=slot+('R'if u==1 else 'L')
            x=u*px
            rail=bore(rail,x,y,848,866,3.6)
            rail=bore(rail,182*u,y,848,866,4.5)
            if i:
                C=C.fuse(box(*sym(u,68,88),*sym(e,66.8,105),980.7,984.7)).clean()
                C=bore(C,x,y,980,986,3.6)
                add('tube_'+key,bore(cz(x,y,865,980.7,8),x,y,864,982,3.75))
            joint(mode+key+'_',x,y,849,984.7 if i else 873,150 if i else 40,6)
            joint('end'+key+'_',182*u,y,834,865,50,8)
            land=bore(box(*sym(u,165,206),y-16,y+16,834,849),182*u,y,833,850,4.5)
            add('host_'+key,land,'steel','site_gauge')
        add('bar_'+slot,rail)
 add('fixed_crown',C)
 return D,M,W
if __name__=='__main__':
 T=unpack('table26');D,M,W=hardware(T)
 V={k:q for k,q in T.items() if not old(k)}
 print(len(T),len(D),len(V),sum(r['g']for r in M if r['group']!='site_gauge'))
 save('station-mass',M);save('station-grip',W);save_cad('ground',D);export('ground',D)
 export('station',V|D)
 print('saved')
 tests=[]
 for k,q in D.items():
    audit(tests,'fit',k,q,V);V[k]=q
 save('station-fit',tests)
 print('checks',len(tests))
