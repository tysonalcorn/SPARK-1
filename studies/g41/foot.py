"""Separate portal foundation review. This model replaces land* only. No physical release."""
from fixture import *
d19=Path(sys.argv[3])
for n,s in [('G41-trial.zip','d8fee88115031dc967bc014780424be96281e2d09162e7da9d04eea3da3e76c0'),('G41-installed.csv','0377efc430da6770e628b7f3d89b6b860b890caa9aefe20b10cfda7248ab798d')]:
    assert h(d19/n)==s
with zipfile.ZipFile(d19/'G41-trial.zip')as z:
    codes=z.read('order.txt').decode().splitlines()
    solids=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
q=dict(zip(codes,solids,strict=True))
assert len(q)==1137
E=environment()
assert len(E)==443 and set(E)<=set(q)
for k,v in E.items():
    assert max(abs(bb(q[k])-bb(v)))<.003 and abs(q[k].Volume()-v.Volume())<.01,k
extra=omit(q,E)
saddle={t['id']:q[t['id']]for t in read(d19/'G41-installed.csv')if t['role']=='saddle'}
assert len(extra)==694
# Two independent 3 x 12 in steel bars, six 2 x 3 in reaction faces.
P={};axes={};inst={}
def anchors(x,y,i,j):
    k=f'F{i}_{j}_{abs(x)}_'
    for n in ['bolt','nut','top','bottom']:
        P[k+n]=a['T_1_1_'+n].translate((x-130,y-130,-12.7))
    axes[k]=(x,y)
    inst[k+'below']=C(x,y,5,147.9,28).cut(C(x,y,112,148,21))
    inst[k+'above']=C(x,y,177.3,300,28).cut(C(x,y,177,210,21))
for i in (-1,1):
    l,r=A(206,282.2,i)
    rail=B(l,r,-152.4,152.4,162.6,175.3)
    for k,(x,y,z,L,_)in bolts.items():
        if k.startswith('base')and i*x>0:rail=tap(rail,x,y,162,176,6.6)
    for j in (-1,0,1):
        y=j*127
        land=B(l,r,y-25.4,y+25.4,149.9,162.6)
        for x in (225*i,263*i):
            rail=tap(rail,x,y,162,176,11)
            land=tap(land,x,y,149,163,11)
            anchors(x,y,i,j)
        P['face'+str(i)+'_'+str(j)]=one(land)
    P['rail'+str(i)]=one(rail)
cad('Footing',P)
L=Log()
env=omit(E,only(table,'land'))|P
assert len(env)==495
L.check('seat',P,env)
L.check('M10 two ends',inst,env)
L.check('blind socket controls',{k:C(x,y,5,136.4,28) for k,(x,y) in axes.items()},env)
L.check('M6 underside',only(tools,'base'),env)
for k,(x,y)in axes.items():
    skip=only(P,k)
    L.check('withdraw M10',{k:C(x,y,175.3,247,21)},omit(env,skip))
    L.check('nut M10',{k:C(x,y,0,149.9,21)},omit(env,skip))
L.check('saddle bodies',P,extra)
L.check('saddle M10 tools',inst,extra)
L.finish('foot-access')
T=Log()
T.check('saddle vs portal',f|table,extra)
T.check('driver after saddle',tools,extra)
# Move only the saddle vs the head to test incipient limits following relative displacement.
riders=omit(extra,saddle)
for key in ['x','y','z']:
    for off in (-2.1,-1,-.3,-.25,-.2,-.1,.1,.2,.25,.3,1,2.1):
        T.check(key+' saddle '+str(off),move(saddle,**{key:off}),riders)
T.finish('trial')
Q=[]
for k,v in P.items():
    Q.append(dict(id=k,proxy_g=round(v.Volume()*.00785,4),kind=('foundation face' if k.startswith('face')else 'plate' if k.startswith('rail')else 'stack'),release=0))
save('foot-mass',Q)
