"""One direct cheek and diaphragm architecture. Preserve adverse fits."""
from shared import *
import tempfile
scratch=tempfile.TemporaryDirectory()
transfer=Path(scratch.name)/'Direct.step'
orig=donor()
assert len(orig)==2033
a={}
from profile31 import profile
def add(k,q,rho=2.70,kg=None):
    assert k not in orig and k not in a
    a[k]=(one(q),rho,kg)
def wall(s):
    name='U24_web_'+('L'if s==1 else 'R')
    q=orient(orig[name],s)
    f=max([i for i in q.Faces()if abs(i.Center().y-135)<.0001 and i.geomType()=='PLANE'],key=lambda t:t.Area())
    sheet=cq.Solid.extrudeLinear(f.outerWire(),f.innerWires(),(0,6.35,0))
    w=72 if s==1 else 81
    foot=[(-192,142),(-72,142),(-70,108),(54,108),(57,142),(176,142),(176,171),(111,171),(w,225),(-w,225),(-111,171),(-192,171)]
    sheet=one(sheet.fuse(face(foot,135,141.35)).clean())
    cuts=[]
    # Retain 3 local behind the original heads. No alteration to skin supports.
    for k,r in ref.items():
        b=txtb(r)
        x,y,z=(b[:3]+b[3:])/2
        if y*s<=0 or z<230:continue
        if k.startswith('U24_tab')and k.endswith('post'):
            cuts.append(box(b[0]-.4,b[3]+.4,138,144,b[2]-.4,b[5]+.4))
        if (k.startswith('U24_')and '_M5x8_'in k)or(k.endswith('_shoulder')and abs(z-462.5)<150):
            cuts.append(bar(x,z,138,144,5.5))
        if k.startswith('S25_')and k.endswith('_spacer') and abs(x)==72:
            cuts.append(bar(x,z,138,144,6.5))
    return one(sheet.cut(*cuts).clean())
def motor():
    # Open throat for radial entry of an oversized rear case.
    p=[(-192,142),(-74,142),(-69,106),(-69,31),(53,31),(53,106),(58,142),(176,142),(176,171),(-192,171)]
    q=face(p,198.0625,206)
    q=q.cut(box(-39.1,23.1,197,207,28,70.5),bar(-8,70.5,197,207,31.1))
    return one(q.cut(*[bar(x,z,197,207,4.5)for x in [-45,29]for z in [48,93]]).clean())
def screw(s,k,x,z,large):
    d,L,h,R,t,ri,ro,af,n=(12,100,12,9.135,2.5,6.5,12,18,12)if large else(8,90,5.4,0,1.6,4.2,8,13,6.5)
    def push(label,q):add(side(s,k+'_'+label),orient(q,s),7.85)
    for label,start in [('seat',206),('back',135-t)]:
        push(label,bar(x,z,start,start+t,ro).cut(bar(x,z,start-.1,start+t+.1,ri)))
    y=206+t
    head=bar(x,z,y,y+h,R).cut(hexagon(x,z,y+h-6,y+h+.5,10))if large else hexagon(x,z,y,y+h,13)
    push('screw',bar(x,z,y-L,y,d/2).fuse(head).clean())
    push('nut',hexagon(x,z,135-t-n,135-t,af).cut(bar(x,z,100,135,d/2)))
for s in [1,-1]:
    for i in [0,1]:
        k=('L' if s==1 else 'R')+str(i)
        x=62*(1 if i else -1);y=125*s
        q=profile(20 if s>0 else 40,657,True).translate((x,y,208))
        offset=(0 if s>0 else 10)*(1 if i else -1)
        q=q.cut(*[bar(x+offset,z,y-12,y+12,3.05)for z in (315,610)])
        if s<0:q=q.cut(*[bar(x,h,y-12,y+12,3.05)for h in (315,610,787,805)])
        if i:q=q.cut(bar(x,415,y-12,y+12,2.56),*[cq.Solid.makeCylinder(2.8,46,(x-23,y,h),(1,0,0))for h in (538,560)])
        add(side(s,'post'+str(i)),q.clean(),kg=round((.0247 if s>0 else .0428)*.45359237*657/25.4,7))
    sheet=wall(s);plate=motor()
    cut=[]
    for j,(x,z)in enumerate(stations):
        cut.extend([bar(x,z,128,208,6.65),bar(x,z,138.35,201.0625,9.65)])
        add(side(s,'sleeve'+str(j)),orient(bar(x,z,138.35,201.0625,9.525).cut(bar(x,z,138,202,6.477)),s),7.85)
        screw(s,'main'+str(j),x,z,True)
    for j,x in enumerate(casters):
        block=box(x-24,x+24,141.35,198.0625,141,169)
        block=block.cut(cq.Solid.makeCylinder(6,25,(x,171,141)),cq.Solid.makeCylinder(13,5,(x,171,166)))
        for i,y in enumerate([x-16,x+16]):
            hole=bar(y,155,130,210,4.4)
            cut.append(hole);block=block.cut(hole)
            screw(s,'caster'+str(j)+str(i),y,155,False)
        add(side(s,'seat'+str(j)),orient(block.clean(),s))
    add(side(s,'inner'),orient(sheet.cut(*cut).clean(),s))
    add(side(s,'outer'),orient(plate.cut(*cut).clean(),s))
    print('side',s,len(a),flush=True)
rows=[]
for k,(q,rho,m) in a.items():
    rows.append(dict(id=k,bounds=fmt(bounds(q)),mm3=round(q.Volume(),6),kg=round(q.Volume()*rho*1.e-6 if m==None else m,9),
        center=fmt(q.Center().toTuple()),basis=('catalog'if m!=None else 'density '+str(rho))))
out('add',rows)
compound=cq.Compound.makeCompound([v[0]for v in a.values()])
compound.exportStep(str(transfer))
qs=cq.importers.importStep(str(transfer)).val().Solids()
for r,q in zip(rows,qs,strict=True):
    assert q.isValid() and max(abs(bounds(q)-txtb(r)))<.002 and abs(q.Volume()-r['mm3'])<.002,r['id']
with zipfile.ZipFile(D/'Direct.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
    z.write(transfer,'Direct.step')
    b=io.BytesIO();compound.exportBrep(b);z.writestr('Direct.brep',b.getvalue())
    z.write(D/'add.csv','add.csv')
scratch.cleanup()
w=option()
for r,(k,q)in zip(rows,w.items(),strict=True):
    assert r['id']==k and q.isValid() and max(abs(bounds(q)-txtb(r)))<.002
print('option solids',len(w),sum(i['kg']for i in rows),flush=True)
