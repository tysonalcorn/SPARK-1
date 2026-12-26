"""Re-index the workpiece on the existing S42 bench. Workpiece coordinates remain fixed."""
from envelope import *
from math import sin,radians
for n,v in [('back-dogs.csv','38974d71b94e1bb033a8fe69e27005c9e38048da735b4fd0d74c032df97f638c'),
 ('back-dogs.zip','ad8498c80adbe98ccd73fdbe0227b7a3d9fb8cd34141d58dfb3edda5216873e5'),
 ('front-dogs.csv','fded58eb4d6d1d284404451015eb2a208e1f79178c400219016d8a0dc56a9044'),
 ('front-dogs.zip','3442254e4def19f8ec2c332bcff8d6d1b3d2a7e992f707d8c05faf43261b7a80')]:
    assert hashlib.sha256((src/n).read_bytes()).hexdigest()==v
def retrieve(name):
    with zipfile.ZipFile(src/(name+'.zip'))as z:
        v=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    with (src/(name+'.csv')).open()as f:t=list(csv.DictReader(f))
    assert len(t)==len(v)
    for row,obj in zip(t,v):
        assert max(abs(bb(obj)-list(map(float,row['bounds'].split()))))<.002
    return {r['id']:w for r,w in zip(t,v)}
line=[];nom=[];act=[];reg=[];late=[]
for z0 in [n/2 for n in range(1025,1218)]:
    m=min(abs(z0+96*k-z) for k in range(-5,6)for z in(218,415,855))
    for phase,di,si,angle in [('nominal',0,0,0),('combined',1.6,1.3,.2),('stress',6,4,1)]:
        r=m-20-di-135*sin(radians(angle))
        p=9-si-max(z0-208,865-z0)*sin(radians(angle))
        line.append(dict(z0=z0,condition=phase,rib=r,post=p,min_mm=min(r,p),pass_plane=int(min(p,r)>0)))
save('phase',line)
for name,article,i in [('front',a,1),('back',b,-1)]:
    ware=retrieve(name)
    clamps={k:q for k,q in ware.items() if k not in article}
    dogs=retrieve(name+'-dogs')
    h=clamps|dogs
    assert len(clamps)==21 and len(dogs)==12
    for z0 in (560.5,536.5,539,541,544.5):
        rig={k:q.translate((0,0,z0-560.5))for k,q in h.items()}
        test('seat',name+' '+str(z0),rig,article,nom)
        if z0 not in (539,544.5):continue
        name_case=name+' '+str(z0)
        for key in rig:
            if key.startswith('dog') or key.startswith('under'):continue
            reg.append(dict(face=name_case,id=key,bounds=' '.join('%.5f'%x for x in bb(rig[key]))))
        for e,ty,tz in product((-.2,.2),(-1.3,1.3),(-1.6,1.6)):
                offsets={k:v.rotate((0,0,536.5),(1,0,536.5),e).translate((0,ty,tz))for k,v in rig.items()if k!='worktop'}
                test('combined',name_case+' '+str((e,ty,tz)),offsets,article,act)
        for k,w in article.items():
            x,y,z,X,Y,Z=bb(w)
            if k.endswith('_M3'):
                u=1 if y>0 else -1
                for dia in (5.6,15,26):
                    tool=cq.Solid.makeCylinder(dia/2,131.05,((x+X)/2,u*168.95,(z+Z)/2),(0,u,0))
                    test('side bit '+str(dia),name_case,{k:tool},rig,late)
            if k.startswith(('J11','Fit_T8_U1','Fit_IO14_S_skin')):
                u=1 if y>0 else -1
                for err in (0,20):
                    envelope=box(x+min(i*200,0)-err,X+max(i*200,0)+err,y+min(u*8,0)-err,Y+max(u*8,0)+err,z-err,Z+err)
                    test('panel box '+str(err),name_case,{k:envelope},rig,late)
                    if err==20:
                        for e,ty,tz in product((-.2,.2),(-1.3,1.3),(-1.6,1.6)):
                            offsets={m:v.rotate((0,0,536.5),(1,0,536.5),e).translate((0,ty,tz))for m,v in rig.items()if m!='worktop'}
                            test('offset panel box',name_case+' '+str((e,ty,tz)),{k:envelope},offsets,late)
save('phase-seat',nom);save('phase-offset',act);save('phase-reference',reg);save('phase-access',late)
print(len(nom),len(act),len(reg),len(late))
