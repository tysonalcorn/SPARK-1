"""Independent L25 targeted rigid seam and mesh recheck."""
from meshcheck import *
L=Path('../L25')
full=s/'results/S46-full.zip'
assert (L/'S46.zip').read_bytes()==full.read_bytes()==(g/'input/S46-full.zip').read_bytes()
def names(path):
    with zipfile.ZipFile(path)as z:return set(z.read('order.txt').decode().splitlines())
def delta(old,new):return len(old-new),len(new-old)
old=names(full);ref=names(L/'reference.zip');alt=names(L/'alternative.zip')
print('S46 to L25 panel, to yaw',len(old),len(ref),len(alt),'removed/added',delta(old,ref),delta(ref,alt))
assert delta(old,ref)==(36,48) and delta(ref,alt)==(44,21)
side=names(Path('../input/SPARK-1-EE47-body.zip'))
print('EE47 predecessor distinct, removed/added vs S46',sorted(side-old),sorted(old-side))
P=model(L/'panels.zip')
assert ref-old==P.keys()
mesh(L,P)
Q=model(L/'pickup.zip')
for path,t in [('panels.step',P),('pickup.step',Q)]:
    b=steplist(L/path)
    assert len(b)==len(t) and all(q.isValid()for q in b)
    pairs=list(zip(sorted(j.Volume()for j in b),sorted(j.Volume()for j in t.values())))
    print(path,'max volume difference, absolute mm3, relative',max(abs(u-v)for u,v in pairs),max(abs(u/v-1)for u,v in pairs))
print('48 + 24 panel/shoe STEP solids valid')
tests=rows(L/'drift2.csv')
count=Counter()
cq.Shape._bool_op.__defaults__=(False,)
for r in tests:
    i=int(r['i']); x,y,z,a=[float(r[q]) for q in ['x','y','z','tilt']]
    condition='near' if abs(x)<=1.5 else 'wide'
    if condition=='wide' and a<.2:continue
    u=1 if i in (0,3) else -1; v=1 if i<2 else -1
    p=(76*u,111*v,923.8)
    ii=3-i
    mover=P[f'L{i}_panel'];target=P[f'L{ii}_panel']
    roll=math.copysign(a,z); yaw=math.copysign(a,y)
    pose=mover.rotate(p,(p[0]+1,p[1],p[2]),roll).rotate(p,(p[0],p[1],p[2]+1),yaw).translate((x,y,z))
    vol=common(pose,target) if near(bb(pose),bb(target)) else 0.
    count[(condition,vol>1e-4)]+=1
    if vol>1e-4:print('hit quadrants',i,ii,'xyz',x,y,z,'mm3',round(vol,5))
    assert (vol>1e-4)==(f'L{ii}_panel'in r['who'])
print('Targeted panel seam, clear and interference',count)
assert count['near',False]==80 and count['wide',True]==6
print('Stored full regression near 80, other small 128, larger 32, failures',sum(int(r['n'])>0 for r in tests))
p=rows(L/'pads.csv')
for dy in ['0.1','0.45']:
    values=[r for r in p if r['guide_mm']==dy and r['datum_error']=='0.05']
    print('Pad envelope at guide',dy,round(min(float(r['low_pct'])for r in values),3),round(max(float(r['high_pct'])for r in values),3))
