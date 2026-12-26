"""Upright envelope and separately landed anti-tip frame. Use unpowered inert article only."""
from model import *
d=Path(sys.argv[2])
for n,h0 in [('tower.csv','fb551b281f560124e77376ff85abbc3edd4a2a54cc51b368f00352b073709430'),
        ('tower.zip','defd52fad5092654bc9c91c4a37a15aab9c7bd2fa6d0b99453cedb453d30f329')]:
    assert h(d/n)==h0
a=readin(d/'tower.csv',d/'tower.zip')
assert len(a)==348
f={};tools={};table={};bolts={}
def p6(name,x,y,z,L,d=-1):
    w=1 if d>0 else -1
    f[name]=one(rod((x,y,z),(0,0,w),6,L).fuse(rod((x,y,z),(0,0,-w),10,6)))
    tools[name+' driver']=rod((x,y,z-6*w),(0,0,-w),9,98)
    bolts[name]=(x,y,z,L,d)
def A(left,right,j):return sorted([left*j,right*j])
def tap(q,x,y,z,Z,d=6):return q.cut(C(x,y,z,Z,d))
def pair(v):return (-v,v)
host=a['T_interface']
for i,j in product(pair(1),repeat=2):
    tag=f'{i}_{j}'
    for axis in 'xy':
        # mill a close-fitting positive shoulder with four 3 mm radius corner reliefs
        xy=(*A(150.07,175.47,i),j*97-19.05,j*97+19.05)
        if axis=='y':xy=xy[2:]+xy[:2]
        l,r,b,t=xy
        q=B(l,r,b,t,172.8,187.3)
        pocket=B(l-.015,r+.015,b-.015,t+.015,172.8,176)
        for x,y in product((l,r),(b,t)):pocket=pocket.fuse(C(x,y,172.8,176,6))
        host=host.cut(pocket)
        for n in pair(9.5):
            X,Y=(i*162.77,j*97+n)if axis=='x'else(j*97+n,i*162.77)
            q=tap(q,X,Y,172,188,6.6)
            host=tap(host,X,Y,162,176)
            p6(f'S{axis}{n}_{tag}',X,Y,187.3,25)
        f[f'shear_{axis}{tag}']=one(q)
table['T_interface']=one(host)
# Lower cradle bridges under both ribs. Transverse member provides two Y restraint faces.
sy=54
member=B(-12.7,12.7,-165,165,792.2,817.6)
for j in pair(1):
    y=sy*j
    lo=B(-252,252,y-19.05,y+19.05,817.6,843)
    hi=B(-252,252,y-19.05,y+19.05,867,892.4)
    stop=B(-12.7,12.7,*A(137,162.4,j),817.6,867)
    for n in pair(6.4):
        member=tap(member,n,149.7*j,792,819,6.6)
        stop=tap(stop,n,149.7*j,817,837)
        p6(f'Ystop{n}_{j}',n,149.7*j,792.2,40,1)
        member=tap(member,0,y+n,792,819,6.6)
        lo=tap(lo,0,y+n,817,837)
        p6(f'Ybar{n}_{j}',0,y+n,792.2,40,1)
    f['yblock'+str(j)]=one(stop)
    for i in pair(1):
        tag=f'{i}_{j}';x=230*i
        post=B(x-19.05,x+19.05,y-19.05,y+19.05,175.3,817.6)
        block=B(x-19.05,x+19.05,y-19.05,y+19.05,843,867)
        foot=B(x-24,x+24,y-24,y+24,162.6,175.3)
        for u,v in product(pair(10),repeat=2):
            X=x+u;Y=y+v
            t=f'{tag}_{u}_{v}'
            post=tap(tap(post,X,Y,175,197),X,Y,797,818)
            block=tap(block,X,Y,842,868,6.6)
            foot=tap(foot,X,Y,162,176,6.6)
            lo=tap(lo,X,Y,816,844,6.6)
            hi=tap(hi,X,Y,866,893,6.6)
            p6('base'+t,X,Y,162.6,30,1)
            p6('cap'+t,X,Y,892.4,90)
        f['leg'+tag]=one(post)
        f['end'+tag]=one(block)
        table['land'+tag]=one(foot)
        X=86.7*i
        jaw=B(X-12.7,X+12.7,y-19.05,y+19.05,843,867)
        for n in pair(9.5):
            jaw=tap(jaw,X,y+n,842,868,6.6)
            hi=tap(hi,X,y+n,866,893,6.6)
            lo=tap(lo,X,y+n,823,844)
            p6(f'top{tag}_{n}',X,y+n,892.4,65)
        f['jaw'+tag]=one(jaw)
    f['under'+str(j)]=one(lo)
    f['upper'+str(j)]=one(hi)
f['Ytie']=one(member)
assert len(bolts)==64
def environment():return a|table|f
if __name__=='__main__':
    cad('Cradle',f|table)
    L=Log()
    L.check('parked',f|table,environment())
    L.check('tool',tools,environment())
    for i,j in product(pair(1),repeat=2):
        tag=f'T_{i}_{j}_'
        env=omit(environment(),only(a,tag))
        for z,Z in [(190,350),(50,162.6)]:
            L.check('M10 '+str(z),{tag:C(130*i,130*j,z,Z,28)},env)
    L.finish('install')
    lower=only(f,'under','Ybar','Ytie','Ystop','yblock')
    caps=only(f,'upper','end','jaw','top','cap')
    grounded=omit(environment(),lower,caps)
    T=Log()
    for d in (0,1,10,20,40,60,100,125,156,190,235,285,345,420,520):
        T.check(f'cradle from X {d}',move(lower,x=d,z=.5),grounded)
    for d in (0,1,10,20,60,100,160):
        T.check(f'upper from Z {d}',move(omit(caps,only(caps,'top','cap')),z=d),grounded|lower)
    T.check('offboard underside',only(tools,'Ybar','Ystop'),lower)
    T.finish('approach')
    U=Log()
    target=only(f,'under','upper','jaw','yblock')
    ring=only(a,'beam_-1_855','beam_1_855','rib_-1_855','rib_1_855','post')
    for i,j,k in ((1,0,0),(0,1,0),(0,0,1)):
        for d in (-2.1,-1.9,-1,1,1.9,2.1):
            U.check(f'{i}{j}{k} {d}',move(ring,d*i,d*j,d*k),target)
    for th in (-1,-.5,-.25,.25,.5,1):
        tilted={k:g.rotate((0,0,175.3),(0,1,175.3),th) for k,g in ring.items()}
        U.check('pitch '+str(th),tilted,target)
    U.finish('contact')
    save('stock',[dict(id=k,proxy_g=round(q.Volume()*(7.85 if k in bolts else 2.70)*.001,4),
        length_mm=bolts[k][3]if k in bolts else '',bounds=txt(bb(q)),release=0)for k,q in f.items()])
