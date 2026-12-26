# SPDX-License-Identifier: MIT
"""Workshop receiver study, cold cartridge only, force constraints unresolved."""
from core import *
def bench(d):
    x=prior('receiver');f={};w={};r={}
    for k,b in x.items():
        if k.startswith('cap'):continue
        if k.startswith(('main','backup')):
            a=b.Center().x
            b=b.translate(((-25 if a>0 else 25)if k.startswith('main')else 0,0,-.25 if k.startswith('main')else -.35))
            if 'post'in k:
                b=b.intersect(cub(-200,200,300,680,0,230)).clean()
        if k in ['screw','crosshead','index','lockcheck']or k.startswith('coupling'):w[k]=b.translate((0,-d-1,0))
        else:f[k]=b.translate((0,-d,0))
    for i,(a,b,A,B) in enumerate([(-194,-183,-194,-174),(246,257,237,257)]):
        r['capture'+str(i)]=cub(a,b,355-d,605-d,195,226).fuse(cub(A,B,355-d,605-d,219.75,226)).clean()
        for y in [385,560]:r['leg'+str(i)+str(y)]=cub(a,b,y-d,y+24-d,0,195)
    return f,w,r
def stage():
    parts=read_gauge('hardware')|read_gauge('covers')
    mass=data('hardware_mass')+data('cover_mass')
    bed=read_gauge('neighbors')
    volumes={k:dims(b)for k,b in (parts|bed).items()}
    cols=[];tot=[];loss=[]
    for side,s,d in [('D',1,60),('U',-1,0)]:
        v={k:flip(t,s)for k,t in (parts|bed).items()if max(s*volumes[k][i] for i in (1,4))>=165}
        def checks(k,m,R,offsets):
            B={i:dims(t)for i,t in R.items()};A={i:dims(t)for i,t in m.items()}
            for step in offsets:
                hit=n=0
                for i,b in A.items():
                    b=(b[0],b[1]+step,b[2],b[3],b[4]+step,b[5])
                    for j,f in B.items():
                        if not bb(b,f):continue
                        n+=1
                        val=intersect(m[i].translate((0,step,0)),R[j])
                        if val>1e-5:hit+=1
                        cols.append(dict(tag=side,label=k,y=step,left=i,right=j,overlap=val,hit=int(val>1e-5)))
                tot.append(dict(tag=side,label=k,y=step,parts=len(m),against=len(R),near=n,hit=hit))
                if hit:print('conflict',side,k,step,hit)
        def pull(fn):
            return {k:v.pop(k) for k in list(v)if fn(k)}
        if s>0:
            checks('hood keys',pull(lambda k:k.startswith('tower_M4')),v,[0,8,19,45])
            checks('hood',pull(lambda k:k.startswith('tower_')),v,[0,2,12,35,75,150])
        checks('lid keys',pull(lambda k:k.startswith(side+'_M4shell')),v,[0,5,18,60])
        for item in ['fore','aft']:checks(item,pull(lambda k:k==side+'_'+item+'_lid'),v,[0,1,12,35,75,125,175,216])
        y=202 if s>0 else 277
        a=343 if s>0 else 302
        checks('terminal tool',{'tool':cub(145,243,y,430,234,a)},{k:t for k,t in v.items()if k not in [side+'_SB50',side+'_XT60']},[0,15,62,98])
        f,w,r=bench(d)
        if s<0:assembly('receiver',f|w|r)
        checks('dock',f|w,v,[220,106,45,12,3,0])
        v.update(f|w)
        keys=read_gauge('keys')
        checks('gate tools',{k:flip(t,s)for k,t in keys.items()if k.startswith(side)},v,[0,10])
        for family in ['latch','toe']:
            checks(family+' screws',pull(lambda k:k.startswith(side+'_'+family+'_M')),v,[0,6,17,50])
            checks(family,pull(lambda k:k.startswith(side+'_'+family)),v,[0,8,32,78])
        checks('guide installation',r,v,[225,100,35,3,0])
        v.update(r)
        q=[j for j in mass if j['group']=='car'and j['id'].startswith(side+'_')]
        mm=sum(float(j['kg'])for j in q)
        xx,yy=[abs(sum(float(j['kg'])*float(j[k]) for j in q)/mm)for k in ('x','y')]
        ns=[j['id']for j in q]
        cart=pull(lambda k:k in w or k in ns)
        pa=[0,5,20,45,60,90,128,151,169,195,220,240]
        checks('draw',cart,v,pa)
        export('out_'+side,f|r|{k:t.translate((0,240,0)) for k,t in cart.items()})
        for move,missing in product(pa,['none','primary','secondary','common']):
            edge=329-d if missing=='common'else 610-d
            span=83 if missing=='primary'else 24
            loss.append(dict(side=side,kg=mm,y=yy+move,distance=move,loss=missing,
              edge=min(edge,328-d+move)-yy-move,width=span-xx,drop=.5 if missing!='primary'else 1.1))
        print(side,len(tot),sum(j['hit']for j in tot))
    save('service',tot);save('checks',cols);save('transfer',loss)
if __name__=='__main__':stage()
