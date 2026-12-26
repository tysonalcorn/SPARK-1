"""S42 two exclusive horizontal inspection arrangements. Original millimetre envelopes, no hardware approval."""
from pathlib import Path
import sys, math
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'s41'),str(here.parent/'s39')]
from tower import *
src=Path('../s41/results')
assert h(src/'tower.zip')=='defd52fad5092654bc9c91c4a37a15aab9c7bd2fa6d0b99453cedb453d30f329'
t=readin(src/'tower.csv',src/'tower.zip')
group={r['id']:r['group']for r in read(src/'tower.csv')}
mat={r['id']:float(r['density_g_cm3'])for r in read(R/'parts.csv') if r['density_g_cm3']!='gauge'}
Z=560.5 # table grid origin. Box midpoint at 536.5 shifts toward low end
def ordered(a,b):return min(a,b),max(a,b)
def slab(a,b,y,Y,z,Z):return box(*[min(a,b),y,z,max(a,b),Y,Z])
def xc(x,X,y,z,d):return rod((min(x,X),y,z),(1,0,0),d,abs(x-X))
def yc(y,Y,x,z,d):return rod((x,min(y,Y),z),(0,1,0),d,abs(y-Y))
def only(q,*tags):return {k:v for k,v in q.items() if k.startswith(tags)}
def one(v):
    assert v.isValid() and len(v.Solids())==1
    return v.Solids()[0]
# One set. The back may be inspected in a different pose after all four upper quarters are removed.
base={k:v for k,v in t.items()if group[k]=='frame' or (group[k]=='bracket' and not k.startswith('heel_'))or k.startswith(('F39_tnut','F39_lug-','F39_lug1','F39_railbolt','F39_slot'))or group[k] in ('tab','stop','mount')}
assert len(base)==240,len(base)
def face(i):
    return {k:v for k,v in t.items()if group[k]in('skin_hardware','panel') and (bb(v)[0]+bb(v)[3])*i>0}
def top(i):
    # Assumed aligned and centred 11 x 7 grid; confirm on the actual commercial top.
    v=slab(-91*i,-72*i,-359,359,Z-551,Z+551)
    holes=[xc(-93*i,-70*i,j*96,Z+k*96,20) for j in range(-3,4)for k in range(-5,6)]
    return one(v.cut(*holes))
def setup(i,j,k,reach=80,at=None,angle=None,extra=0):
    # Workholding keep-outs only. The lower post is X=-62*i, work face at X=+62*i.
    t0=f'{i}_{j}_{k}'
    a=math.asin(67/reach) if angle==None else angle
    oy=192*j;oz=Z+288*k
    th=-math.degrees(a)*j*k
    y=oy-j*reach*math.sin(a);z=oz-k*reach*math.cos(a)
    # 3 mm load spreader at each centre. Ignore elastomer compression.
    p={}
    p['caul'+t0]=slab(-52*i,-49*i,125*j-10,125*j+10,Z+244*k-18,Z+244*k+18)
    a0=-49 if at is None else at
    p['stem'+t0]=xc(-110*i,-72*i,oy,oz,19.8)
    p['upright'+t0]=xc(-72*i,112*i,oy,oz,25)
    p['pad'+t0]=xc(a0*i,(a0+8)*i,y,z,20+extra)
    b,c=ordered(oz-k*12.5,oz-k*(reach+11))
    p['reach'+t0]=slab((a0+8)*i,(a0+38)*i,oy-11-extra/2,oy+11+extra/2,b,c).rotate((0,oy,oz),(1,oy,oz),th)
    return p
def tools(i):
    q={'worktop':top(i)}
    for j,k in product([-1,1],repeat=2):q.update(setup(i,j,k))
    return q
def coupon():
    # One dedicated 230 gauge. The upper 96 mm spacing reuses actual S40 rear-left station solids.
    a=t['rib_-1_218'].rotate((-62,0,218),(-61,0,218),90).translate((0,125,467))
    for z in (637,733):a=a.cut(yc(113,137,-62,z,4.6))
    p={'sample230':one(a)}
    p.update({k:v for k,v in t.items() if 'U1_rear_L_' in k})
    p['section_96']=one(t['Fit_IO14_S_skin_L'].intersect(box(-77,165,622.35,-47,172,748.35)))
    assert abs(p['section_96'].Volume()-10014.1463)<.01
    # Y up. Nominal 38.1 flat owner top. 25 from edge. Caul both sides.
    p['worktop']=box(-87,76.9,495,133,115,875)
    for n,z in enumerate((596,774)):
        p['caul'+str(n)]=box(-72,135,z-15,-52,138,z+15)
        p['lower'+str(n)]=box(-78,73.9,z-15,-46,76.9,z+15)
        p['armTop'+str(n)]=box(-101,138,z-12,-52,158,z+12)
        p['armBot'+str(n)]=box(-101,53.9,z-12,-52,73.9,z+12)
        p['rail'+str(n)]=box(-111,47,z-8,-101,190,z+8)
    return p
def export(name,p,article):
    typ={k:group.get(k,'rail' if k=='sample230'else 'section') if k in article else 'bench envelope'for k in p}
    write(name,p,typ)
    checks=seat(p)
    save(name+'-pairs',checks)
    print(name,len(p),sum(x['candidates']for x in checks),sum(x['hits']for x in checks),flush=True)
if __name__=='__main__':
    q=coupon()
    m={k:v for k,v in q.items()if k in t or k in ('sample230','section_96')}
    export('local',q,m)
    for i,d in ((-1,'back'),(1,'front')):
        z=base|face(i)
        export(d,z|tools(i),z)
    print('station union',len(base|face(1)|face(-1)))
