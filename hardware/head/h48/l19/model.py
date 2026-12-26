"""L19 dual path, at the stationary head datum only. No manipulation or motion."""
from core import *
from collections import Counter
def original():
    if not Path('retained.zip').is_file():
        f,u,g=load();export('retained',f|u|g)
    with zipfile.ZipFile('retained.zip')as z:
        keys=z.read('order.txt').decode().splitlines()
        solids=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    assert len(set(keys))==len(solids)==985
    D=dict(zip(keys,solids))
    return [{k:D[k]for k in keys[u:v]}for u,v in [(0,331),(331,921),(921,985)]]
frame,upper,guard=original()
P=upper['L_crown_plate'];before=vol(P)
metal={};rows=[];test=[]
def add(k,p,role,mat='steel',mass=None):
    q=p.clean()
    assert q.isValid()and len(q.Solids())==1,k
    metal[k]=q
    rows.append(dict(id=k,role=role,material=mat,grams=round(mass if mass else vol(q)*(.0027 if mat=='6061'else .00785),5),bounds=' '.join('%.6f'%v for v in bb(q)),release=0))
def probe(label,k,q,pool):
    u=bb(q);hits=[]
    for j,m in pool.items():
        if overlap(u,bb(m)):
            v=vol(q.intersect(m))
            if v>1.e-5:hits.append((j,v))
    test.append(dict(test=label,id=k,targets=len(pool),hits=len(hits),names=' '.join(a for a,v in hits),mm3=round(sum(v for a,v in hits),6),release=0))
    if hits:print(label,k,hits[:4])
for b in (-1,1):
    seat=box(-88,88,*sym(b,99.6,150.4),865,877.7)
    for a in (-1,1):
        key=str(a)+'_'+str(b)
        x=a*16
        strap=box(x-8,x+8,*sym(b,99.6,150.4),832.3,845)
        for t in (-1,1):
            y=b*(125+15*t)
            seat=seat.cut(cz(x,y,864,879,2.85));strap=strap.cut(cz(x,y,831,846,2.5))
            add('yoke_M5_'+key+str(t),cap(x,y,877.7,2.5,5,45,4,4.36),'primary')
        add('strap_'+key,strap,'primary','6061')
        x,y=a*76,b*111
        # Primary stay screw pocket and two horizontal collar attachment positions.
        leg=box(*sym(a,69.3,82),y-6.35,y+6.35,877.7,980.7).cut(cz(x,y,877,895.5,2.5)).cut(cz(x,y,967,981,2))
        for z in [900,954]:leg=leg.cut(cx(*sym(a,71,83),y,z,1.5))
        add('stay_'+key,leg,'primary','6061')
        seat=seat.cut(cz(x,y,864,879,2.85)).cut(cz(x,y,864,870.5,4.9))
        foot=cap(0,0,0,2.5,5,20,4,4.36).rotate((0,0,0),(1,0,0),180).translate((x,y,870.5))
        add('stay_M5_'+key,foot,'primary')
        P=P.cut(cutseat(x,y,984.7))
        add('crown_M4_'+key,flat(x,y,984.48,12),'primary')
    add('seat_'+str(b),seat,'primary','6061')
    y=b*51
    # Supplier reserves. Undrilled keep-outs include the entire channel section.
    beam=box(-225,225,y-21.25,y+21.25,870.5,893.5).fuse(box(-225,-223,y-21.25,y+21.25,733.5,893.5))
    add('MT_BR30_'+str(b),beam,'bracket','rated envelope',880)
    hi=box(-38.1,38.1,y-38.1,y+38.1,893.5,918.9)
    hi=hi.cut(cz(0,y,893,919,5)).cut(cz(0,y,909,919,6.2))
    low=box(-38.1,38.1,y-38.1,y+38.1,854.625,867.325)
    for a,t in product((-1,1),repeat=2):
        X,Y=27*a,y+28*t
        hi=hi.cut(cz(X,Y,893,920,2.85))
        low=low.cut(cz(X,Y,854,868,2.5))
        add('shoe_M5_'+str((a,t,b)).replace(', ','_'),cap(X,Y,918.9,2.5,5,60,4,4.36),'shoe')
    # Positive fore-and-aft keeper underneath the bracket. Inside bend tangent X227, inner radius 6.35.
    z=870.5
    section=cq.Workplane('XZ',origin=(0,y+12.7,0)).moveTo(-221,z).lineTo(227,z).threePointArc((231.490128,z+1.859872),(233.35,z+6.35)).lineTo(233.35,z+19).lineTo(236.525,z+19).lineTo(236.525,z+6.35).threePointArc((233.735192,z-.385192),(227,z-3.175)).lineTo(-221,z-3.175).close()
    strip=section.extrude(25.4).val()
    for a in [-1,1]:
        X=a*16
        strip=strip.cut(cutseat(X,y,z))
        low=low.cut(cz(X,y,854,868,2))
        add('stop_M4_'+str(a)+'_'+str(b),flat(X,y,z-.22,12),'shoe')
    add('keeper_'+str(b),strip,'shoe','6061')
    add('block_'+str(b),hi,'shoe','6061')
    add('under_'+str(b),low,'shoe','6061')
    # #562125 male pilot and M10 stud. Model the replacement foot and jack as ONE envelope.
    jack=cz(0,y,918.9,980.45,25).fuse(cz(0,y,909.9,918.9,5.95)).fuse(cz(0,y,896.9,909.9,5))
    add('AMF_75788_'+str(b),jack,'jack','rated envelope',630)
    pad=cz(0,y,980.7,984.7,26)
    probe('crown_land',str(b),pad,{k:q for k,q in upper.items() if k!='L_crown_plate'})
    P=P.fuse(pad)
# Cut only the interior of the temporary parked collar. Report disconnected material.
subs=[]
for k,q in list(guard.items()):
    if not k.startswith('N9_fixed_'):continue
    y=51*int(k.split('_')[-1])
    t=q.cut(box(-41,41,y-41,y+41,892,927)).cut(cz(0,y,926,982,28)).clean()
    print('guard',k,[round(s.Volume(),2)for s in t.Solids()],t.isValid(),flush=True)
    subs.append(dict(id=k,original=vol(q),remaining=vol(t),solids=len(t.Solids())))
    assert t.isValid()and len(t.Solids())==1
    guard[k]=t
P=P.clean()
subs.append(dict(id='L_crown_plate',original=before,remaining=vol(P),solids=len(P.Solids())))
save('modified',subs)
assert P.isValid()and len(P.Solids())==1
upper['L_crown_plate']=P
print('crown volume',before,vol(P),flush=True)
save('installed',rows)
for (k,q),(j,m)in combinations(metal.items(),2):
    if overlap(bb(q),bb(m)):probe('pair',k,q,{j:m})
for k,q in metal.items():
    for label,pool in [('frame',frame),('upper',upper),('guard',guard)]:probe(label,k,q,pool)
probe('crown','L_crown_plate',P,{k:q for k,q in upper.items()if k!='L_crown_plate'})
save('fit',test)
print(Counter((r['test'],bool(r['hits']))for r in test),flush=True)
if any(r['hits']for r in test):sys.exit(1)
save_cad('hardware',{k:p for k,p in metal.items() if not k.startswith(('AMF','MT_BR'))}|{'L_crown_plate':P}|{k:v for k,v in guard.items()if k.startswith('N9_fixed')})
export('integrated',frame|guard|upper|metal)
