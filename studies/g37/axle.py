"""Axle and adapter gauges. No supplier geometry or rated assembly."""
from common import *
from math import cos,sin,radians
v=stock()
print('live',len(v),flush=True)
keep={k:q for k,q in v.items()if not(k.startswith(('fork_','wheelbolt'))or k.startswith('G25_')and k.split('_')[-1] in ['tire','cap','rear','face','port0','port1','pilot'])}
assert len(keep)==2161-26
rows=[]
def make(center):
    group={}
    for sign,n in [(-1,'R'),(1,'L')]:
        def ax(x,z,r,u,v):
            return cylinder((x,u*sign,z),(0,sign,0),r,v-u)
        for label,r,a,b in [('tire',70,-22,22),('hub',60,-37,-22),('rotor',46,-87,-37),('ports',46,-117,-87)]:
            group[label+'_'+n]=ax(-8,70,r,center+a,center+b)
    return group
pick=238
# Machined yoke gauge. Keep the existing portal bore locations and hardware.
gauge=make(pick)
carriers={}
bolts={}
record=[]
wrenches=[]
for sign,n in [(-1,'R'),(1,'L')]:
    def ax(x,z,r,u,v):
        return cylinder((x,u*sign,z),(0,sign,0),r,v-u)
    def block(x,X,a,b,z,Z):
        return B(x,X,*sorted((sign*a,sign*b)),z,Z)
    face=pick-37
    seat=face-10
    yoke=block(-59,43,135,145,146,204)
    for x in [-45,29]:
        for z in [166,192]:
            yoke=yoke.fuse(ax(x,z,11,143,157),ax(x,z,8.5,129,138)).cut(ax(x,z,5.5,128,158))
            wrenches.append((n,'portal',ax(x,z,5,167,350),ax(x,z,8.135,157,350),x,z))
    yoke=yoke.fuse(block(-31,15,135,face,134,149),block(-31,15,seat,face,118,147),
                   ax(-8,70,63,seat,face)).cut(ax(-8,70,46.05,seat-1,face+1))
    for i in range(5):
        angle=radians(90+i*72)
        x=-8+52*cos(angle)
        z=70+52*sin(angle)
        yoke=yoke.cut(ax(x,z,3.3,seat-1,face+1))
        k=f'M6_{n}_{i}'
        bolts[k]=single(ax(x,z,3,seat,seat+20).fuse(ax(x,z,5.11,seat-6,seat)))
        gauge['hub_'+n]=single(gauge['hub_'+n].cut(ax(x,z,3,face-1,face+12)))
        wrenches.append((n,k,ax(x,z,3.5,seat-110,seat-6),ax(x,z,5.11,seat-110,seat),x,z))
    carriers['yoke_'+n]=single(yoke.clean())
assembly=gauge|bolts|carriers
targets=keep|assembly
report=[]
screen('mounted',assembly,targets,report)
screen('to removable rear skin',carriers,{k:q for k,q in keep.items()if k.startswith('T8_L0_rear_')},report,True)
for key,q in assembly.items():
    mass=2.81 if key.startswith('yoke')else 7.85 if key.startswith('M6')else 0
    record.append(dict(id=key,volume_mm3=round(q.Volume(),4),kg=round(q.Volume()*mass/1e6,6)if mass else 'TBD',
                       geometry='attachment' if mass else 'supplier reserve',release=0))
for n,k,tool,shank,x,z in wrenches:
    if k=='portal':
        ext='fore' if x==29 else 'aft'
        key=f'forkbolt_{n}_{ext}_{int(z>180)}'
        q={t:b for t,b in targets.items() if t!=key and t.startswith(('portal_','yoke','tire','rotor','hub','M6','forkbolt','pod_','ports_'))}
        screen('portal driver', {key:tool},q,report)
        screen('portal screw',{key:shank},q,report)
    else:
        q={j:a for j,a in assembly.items()if j!=k}
        screen('loose wheel driver',{k:tool},q,report)
        screen('loose wheel screw',{k:shank},q,report)
for a in [r for r in report if r['hits']]:print(a,flush=True)
save(out/'wheel-staging.csv',report)
save(out/'wheel-items.csv',record)
local={k:v for k,v in keep.items()if k.startswith(('forkbolt_','portal_','G25_'))and '_tool'not in k}
write_views(out,'adapter',{'unskinned':local|assembly,'rear_access':{k:v for k,v in assembly.items()if '_L'in k}})
for center in [230,234,236,238,240,242,244]:
    screen(str(center),make(center),keep,rows,True)
    print(center,[(r['id'],r['hits'],r['gap_mm'],r['nearest'])for r in rows[-4:]],flush=True)
save(out/'wheel-gauges.csv',rows)
