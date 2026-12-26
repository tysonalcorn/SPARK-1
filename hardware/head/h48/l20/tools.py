"""Independent replay of sequenced drivers and stopped controls on frozen inputs."""
from core import *
def get(name):
    with zipfile.ZipFile(name+'.zip')as z:
        return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
tbl=get('table'); F=get('receiver')
parts={r['id']:r['group'] for r in csv.DictReader(open('mass.csv'))}
B={k:q for k,q in tbl.items()if parts.get(k,'').startswith('bench')}
A={k:q for k,q in tbl.items()if k not in B}
H={k:q for k,q in A.items()if k in parts}
guard={k:q for k,q in A.items()if k.startswith(('N9_fixed','G2_','N9_door','N9_insert','N9_cap','N9_rivet'))}
assert len(guard)==64 and len(A)==730 and len(H)==77
group=['collar foot','drive foot','race','frame','motor','spinning hub','spinning lid','spinning crown']
res=[]
def check(case,tag,k,q,pool):
    hit=[]
    for j,v in pool.items():
        if j==k or not overlap(bb(q),bb(v)):continue
        y=vol(q.intersect(v))
        if y>1.e-5:hit.append((j,y))
    res.append(dict(receiver=case,phase=tag,id=k,targets=len(pool)-int(k in pool),hits=len(hit),other=' '.join(o for o,v in hit),mm3=round(sum(v for o,v in hit),6),release=0))
def things(i):return {k:v for k,v in H.items()if group.index(parts[k])<=i}
def center(q):
    x,y,z,X,Y,Z=bb(q)
    return (x+X)/2,(y+Y)/2,z,Z
for case,env in [('table',B),('footed control',F)]:
    for k,q in env.items():
        if k.startswith(('bench_M8','top1','top-','cap1','cap-')):
            x,y,z,Z=center(q)
            a=5.5 if case=='table'else 4.5
            check(case,'foundation tool early',k,cz(x,y,Z,Z+110,a),env)
            check(case,'foundation tool late',k,cz(x,y,Z,Z+110,a),env|A)
    for k,q in H.items():
        if k.startswith('stay_M5'):
            x,y,z,Z=center(q)
            check(case,'offboard inverted',k,cz(x,y,z-130,z,3.5),things(0))
        if k.startswith(('lower_M5','yoke_M5','outer_M5','case_M5','inner_M5','cap_M4','mount_M4')):
            x,y,z,Z=center(q)
            h=Z+.22 if k.startswith('mount_M4')else Z
            radius=2.5 if k.startswith('mount_M4')else (2.95 if k.startswith('cap_M4')else 3.5)
            g=group.index(parts[k])
            obs=env|things(g)
            tag='lower' if g<2 else 'drive'
            check(case,tag+' early 125mm bit',k,cz(x,y,h,h+125,radius),obs)
            check(case,tag+' early head insertion',k,cz(x,y,h,h+Z-z+10,4.47 if 'M5' in k else (4.48 if k.startswith('mount')else 3.6)),obs)
            check(case,tag+' early 30mm handle',k,cz(x,y,h+125,h+220,15),obs)
            check(case,tag+' late bit',k,cz(x,y,h,h+125,radius),env|A)
        if k.startswith('seat'):
            x,y,z,X,Y,Z=bb(q);s=-1 if y<0 else 1
            blank=box(x,X,y,Y,z,Z+140).cut(box(-16,16,*sym(s,135,153),864,1100))
            for dx,dy in product([-1,0,1],[-1,1]):
                check(case,'seat descent '+str((dx,dy)),k,blank.translate((dx,dy,0)),env)
        if k.startswith(('strap_','lower_bar_')):
            x,y,z,X,Y,Z=bb(q)
            if k.startswith('strap'):
                check(case,'lower strap rise',k,box(x,X,y,Y,z-9,Z),env)
            else:
                # The two shallow lips cannot slide horizontally over a completed channel.
                for a in (0,1):
                    check(case,'under rail central approach '+str(a),k,q.translate((0,-(y+Y)/2*a,-6)),env)
                check(case,'under rail rise',k,box(x,X,y,Y,z-6,Z).cut(box(x-1,X+1,(y+Y)/2-19.85,(y+Y)/2+19.85,867,871)),env)
    for k,q in guard.items():
        if k.startswith('G2_M3'):
            x,y,z,X,Y,Z=bb(q);s=1 if X>0 else -1;dist=max(abs(x),abs(X))
            check(case,'collar slim bit',k,cx(*sym(s,dist,dist+110),(y+Y)/2,(z+Z)/2,1.6),env|A)
    for j in [0,1]:
        E=env|things(1)
        pool={k:q for k,q in E.items()if k.startswith(('rail_drive','upper-','upper1','locator_'))}
        for k,v in H.items():
            if k.startswith('lower_bar'):
                for delta in [.5,.9]:
                    # Closed lip around rail, shift BOTH clamp and base parts together.
                    check(case,'lip shift '+str(delta)+' sign'+str(j),k,v.translate((0,delta*(2*j-1),0)),pool)
        for delta in [.2,.3]:
            check(case,'pin shift '+str(delta)+' sign'+str(j),'base',H['base'].translate((delta*(2*j-1),0,0)),pool)
save('access',res)
from collections import Counter
print(Counter((a['receiver'],a['phase'])for a in res if a['hits']))
print('records',len(res))
