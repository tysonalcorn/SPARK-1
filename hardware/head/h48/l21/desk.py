"""Direct tabletop alternative. M6 grid modeled at major diameter. Machine table anchorage is external."""
from core import *
H=unpack('head')
r={a['id']:a for a in csv.DictReader(open('mass.csv'))}
A={k:q for k,q in H.items()if r[k]['group'] in ('upper','spinning crown')}
assert len(A)==596
P=box(-50.8,50.8,-50.8,50.8,968,980.7)
grid=box(-150,150,-150,150,955,968)
B={}
for x in [12.5+25*i for i in range(-6,6)]:
    for y in [12.5+25*i for i in range(-6,6)]:
        grid=bore(grid,x,y,954,969,3)
        if abs(x)==abs(y)==37.5:
            P=bore(P,x,y,967,982,3.5)
            P=bore(P,x,y,974,982,5.5)
            B['plate_M6_'+str((x,y))]=cap(x,y,974,3,6,16,5,5)
        if abs(x)==abs(y)==112.5:
            B['site_M6_'+str((x,y))]=cap(x,y,0,3,6,22,5,5).rotate((0,0,0),(1,0,0),180).translate((0,2*y,942.3))
for x,y in station(30,6,30):P=bore(P,x,y,967,982,2)
base={'grid_54638':grid.clean(),'square':P.clean()}
items=base|B|A
save_cad('adapter',{'square':base['square']}|B)
out=[]
def check(k,v,pool,stage):
    ks=[]
    for j,q in pool.items():
        if k==j or not overlap(bb(v),bb(q)):continue
        h=vol(v.intersect(q))
        if h>1e-5:ks.append((j,round(h,4)))
    if ks and 'late' not in stage:print(stage,k,ks[:4],flush=True)
    out.append(dict(id=k,stage=stage,targets=len(pool)-int(k in pool),hits=len(ks),details=str(ks),release=0))
for k,q in (base|B).items():check(k,q,items,'seated')
for k,q in items.items():
    if k.startswith(('plate_M6','mount_M4','site_M6')):
        x,y,z,X,Y,Z=bb(q);x=(x+X)/2;y=(y+Y)/2
        if k.startswith('site'):s=-1;z0=z;seat=942.3;rad=5.2;obs={'grid':grid}
        elif k.startswith('plate'):s=1;z0=Z;seat=974;rad=5.2;obs=base|B
        else:s=1;z0=Z;seat=Z-2.48;rad=4.48;obs=base|B|{'crown':A['crown']}
        for m,n,t,name in [(seat,z0+s*50,rad,'insertion'),(z0,z0+s*125,2.5 if rad<5 else 4,'bit'),(z0+s*125,z0+s*220,15,'handle')]:
            # Countersunk head is a frustum. Translate its top flat back through open space.
            if name=='insertion' and rad<5:m=z0
            v=cz(x,y,*sorted([m,n]),t)
            check(k,v,obs,name)
            if name=='bit':check(k,v,items,'late bit')
for delta in [0,.15,.35,.55]:
    for deg in [0,.1,.25]:
        q=base['square'].rotate((0,0,0),(0,0,1),deg).translate((delta,0,0))
        check('plate',q,B,'plate late shift '+str((delta,deg)))
save('dock-access',out)
export('desk',items)
save('desk',[dict(id=k,g=(round(vol(q)*(.0027 if k=='square'else .00785),5) if k!='grid_54638' else 3100),release=0)for k,q in (base|B).items()])
print(len(items),len(out),sum(float(r[k]['g'])for k in A),vol(P)*.0027)
