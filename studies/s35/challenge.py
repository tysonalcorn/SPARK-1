"""R36 challenges with the integrated L11 and separate station translations. No commands to hardware."""
from baseline import *
from math import hypot,degrees,atan2,radians,sin,cos,tan,acos
R=Path(sys.argv[6])
pin(R/'register.csv','4b8ee2dae8a87d8053a044bf97d2f66001bc6e60060459e789dcac18ec2a08e0')
pin(R/'mounts.zip','7351a80409cd6729b384fd636b7e82b68186b0f3d4d78bd9e79e53b29b7cc6a9')
with zipfile.ZipFile(R/'mounts.zip')as z:
    sensor=dict(zip(z.read('parts.txt').decode().splitlines(),unzip(R/'mounts.zip','parts.brep'),strict=True))
pre=front=body['Front']
for item in read(R/'register.csv'):
    if item['replaces']:del body[item['replaces']]
body.update(sensor)
assert len(body)==2161
ids={k for k in sensor if k.startswith(('J11_N0','J11_N1','J11_N2'))}|{'J11_N','J11_shelf0','J11_shelf1'}
def tube(start,end,r):
    v=np.array(end)-np.array(start)
    return cq.Solid.makeCylinder(r,np.linalg.norm(v),tuple(start),tuple(v/np.linalg.norm(v)))
def test(q,shapes,exclude):
    a=bbox(q)
    touched=[]
    for k,s in shapes.items():
        if k in exclude or not overlap(a,bb[k]):continue
        vol=abs(q.intersect(s).Volume())
        if vol>1.e-6:touched.append('%s=%.6f'%(k,vol))
    return ' '.join(touched)
poses=[]
rays=[]
lim=degrees(acos((261**2+300**2-50**2)/(2*261*300)))
for x in (194,189,185):
    shift=x-194
    shelves=front
    for y in (-14,14):
        shelves=shelves.cut(cyl(180+shift,y,494,1.5,7))
    moved={k:body[k].translate((shift,0,0)) for k in sorted(ids)}
    moved['J11_shelf']=shelves
    env=body|moved
    bb={k:bbox(s)for k,s in env.items()}
    for k,s in moved.items():
        poses.append(dict(X=x,item=k,kind='station fit',missing_land_mm3='',hits=test(s,env,{k}),release=0))
    for y in (-14,14):
        bore=cyl(180+shift,y,494,1.5,7)
        # Continuity check at the outer edge of a 3 mm radial annulus for first 4 mm depth.
        land=cyl(180+shift,y,495,4.5,4)
        amount=abs(land.cut(front).Volume())
        poses.append(dict(X=x,item=str(y),kind='thread land',missing_land_mm3=round(amount,6),
            hits=''if amount<1.e-6 else 'void %.6f mm3'%amount,release=0))
        probe=cyl(180+shift,y,420,1.7,68)
        poses.append(dict(X=x,item=str(y),kind='driver gauge',missing_land_mm3='',hits=test(probe,env,set()),release=0))
    for h in (290,300):
        for sign in (-1,1):
            for a in (0,2.2,3,5,6.25,6.3,6.35,6.4,lim,6.5):
                t=h*cos(radians(a))-8
                y=sign*h*sin(radians(a))
                center=min((-22,0,22),key=lambda q:abs(q-y))
                axis=t-x
                dev=1+degrees(atan2(abs(y-center)+2.5,axis-1))
                # Two straight pupils with a 0.15 mm radial guard, ignoring the originating optical package.
                hit=[]
                for dy in (-1.5,1.5):
                    s=tube((x,center+dy,478),(t,y,478),.15)
                    fail=test(s,env,{'J11_N%d_tof'%(1+center//22)})
                    if fail:hit.append(fail)
                rays.append(dict(X=x,radius_mm=h,angle_deg=round(sign*a,7),lateral=center,margin_deg=round(9-dev,7),
                    C1_range_mm=round(hypot(t-253,y),7),pupil_hits=' / '.join(hit),
                    angular_and_pupil_check=int(dev<=9 and 40<=axis<=300 and not hit),release=0))
write('front-fit.csv',poses)
write('front-ray.csv',rays)
for x in (194,189,185):
    print(x,[(t['item'],t['hits'][:90]) for t in poses if t['X']==x and t['hits']][:6],[(r['margin_deg'],r['pupil_hits'][:80]) for r in rays if r['X']==x and r['radius_mm']==300 and r['angle_deg'] in [6.35,round(lim,7)]])
# Limit checks. Rear stops could be installed early. Neither is counted as available control.
items={k:body[k] for k in ('A30','hood','floor','drawbar')}
stops={k:v for k,v in (locks|rearstops).items() if k.endswith('_L')or k.endswith('_1_spacer')}
holds=[]
for x in (0,150,175,190,210,260,280,300,335,360,375,390,400,401,405):
    for k,s in stops.items():
        for n,q in items.items():
            placed=q.translate((x,0,-.3))
            h=abs(s.intersect(placed).Volume())if overlap(bbox(s),bbox(placed))else 0
            holds.append(dict(travel=x,stop=k,body=n,interference_mm3=round(h,7),release=0))
write('mistiming.csv',holds)
print('stop witness',[(k,n,max(r['interference_mm3'] for r in holds if r['stop']==k and r['body']==n)) for k in stops for n in items])
# Keep optics at X185 but stagger shelf attachment ahead of the yoke.
import re
bar=body['J11_N'].translate((-9,0,0)).intersect(B(160,201,-42,42,460,491))
trial=dict(moved)
for i,y in enumerate((-16,16)):
    trial['J11_shelf'+str(i)]=body['J11_shelf'+str(i)].translate((9,y/8,0))
    bar=bar.fuse(B(174.84,194,y-4,y+4,491,495)).cut(cyl(189,y,490,1.7,7))
    front=front.cut(cyl(189,y,494,1.5,7))
trial['J11_shelf']=front
trial['J11_N']=bar.clean()
env=body|trial
bb={k:bbox(s) for k,s in env.items()}
aud=[]
def inspect(k,q,exclude,mode):
    aud.append(dict(mode=mode,item=k,hits=test(q,env,exclude),release=0))
for k,s in trial.items():
    assert len(s.Solids())==1 and s.isValid()
    inspect(k,s,{k},'candidate')
for i,y in enumerate((-16,16)):
    for r in (1.7,2.75,3.5,4.5):
        inspect(str(y),cyl(189,y,394,r,94),{'J11_shelf'+str(i)},'driver %.2f'%r)
        inspect(str(y),cyl(189,y,394,r,94),{'J11_shelf'+str(i)}|panel,'leaf off %.2f'%r)
    for z in (0,1,2,3):
        loss=cyl(189,y,495+z,4.5,1).cut(pre).Volume()
        aud.append(dict(mode='material missing z'+str(495+z),item=str(y),hits='' if loss<.00001 else 'missing %.6f mm3'%loss,release=0))
for k in trial:
    if '_fix' not in k:continue
    ax=bb[k]
    mid=(ax[:3]+ax[3:])/2
    inspect(k,cyl(ax[3],mid[1],mid[2],1.1,60,X),{k},'M2 straight')
for y in (-22,0,22):
    inspect(str(y),B(171,182.84,y-6.48,y-4.69,469.75,486.25),set(),'wire slot')
for z in (478,473,483):
    for a in (-lim,-6.35,6.35,lim):
        sign=1 if a>0 else -1
        t=300*cos(radians(a))-8
        y=300*sin(radians(a))
        for dy in (-1.5,1.5):
            inspect('%.6f %.2f %d'%(a,dy,z),tube((185,sign*22+dy,478),(t,y,z),.15),
                {'J11_N%d_tof'%(1+sign)},'pupil')
write('staggered.csv',aud)
print('staggered hits',[(r['mode'],r['item'],r['hits'][:65]) for r in aud if r['hits']][:14])
outs=[]
for k,s in trial.items():
    density=1.03 if k=='J11_N' else 2.70 if k=='J11_shelf' else 0
    outs.append(dict(index=len(outs)+1,replace_id=k,delta_g=round((s.Volume()-body[k].Volume())*density*.001,7),
        bounds=fmt(bbox(s)),release=0))
write('staggered-ids.csv',outs)
p=OUT/'staggered.step'
cq.Compound.makeCompound(list(trial.values())).exportStep(str(p))
data=re.sub(rb"FILE_NAME\(.*?\);",b"FILE_NAME('SPARK-1 S35 alternative','2026-12-25T00:00:00',('SPARK-1'),('SPARK-1'),'CadQuery','OCCT','');",p.read_bytes(),count=1,flags=re.S)
p.write_bytes(b'\n'.join(r.rstrip() for r in data.splitlines())+b'\n')
m=cq.importers.importStep(str(p)).val()
assert m.isValid() and len(m.Solids())==len(trial)
print(len(trial),sum(r['delta_g']for r in outs))
