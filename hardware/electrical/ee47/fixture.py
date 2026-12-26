"""External, stationary, separately founded fit gauges. One port at a time."""
from base import *
def rows(k):return read(O/(k+'.csv'))
rm={r['cad_id']for r in read(I/'retired.csv')if r['cad_id']not in ('','K24_SL09_hub')}
B={r['key']:list(map(float,r['bounds'].split()))for r in rows('baseline')if r['key']not in rm}
probes=[];loss=[];meta=[]
for c in 'ABC':
 data=[r for r in rows('dims')if r['case']==c]
 for g in sorted({r['group']for r in data if r['group']in ('D0','U0','D1')}):
    s=-1 if g=='U0'else 1
    tag=c+'-'+g
    F={r['key']:list(map(float,r['aabb'].split()))for r in data if r['group']!=g[0]+'cover'}
    floor=F[g+'tray'][2];edge=max(map(abs,F[g+'bed'][1::3]))
    def block(t):
        x,y,z,X,Y,Z=t;return[x,min(s*y,s*Y),z,X,max(s*y,s*Y),Z]
    J={}
    for code,x,drop in [('primary',49,0),('catch',83,.5)]:
        for i in [-1,1]:
            def add(key,y,z,Y,Z):
                a=block([i*x-12,y,z,i*x+12,Y,Z]);k=code+str(i)+key
                J[k]=a
                meta.append(dict(station=tag,ordinal=len(J)-1,key=k,bounds=raw(a)))
            add('rail',edge+2,floor-20-drop,edge+290,floor-drop)
            add('stop',edge+268,floor-drop,edge+278,floor+28-drop)
            for j,y in enumerate([edge+40,edge+230]):
                add('leg'+str(j),y,0,y+24,floor-20-drop)
    def compare(stage,k,a,targets):
        hits=[name for name,b in targets.items()if near(a,b)]
        probes.append(dict(station=tag,stage=stage,key=k,pairs=len(targets),conflicts=len(hits),hit=' '.join(hits)))
    for n,(key,a)in enumerate(J.items()):
        compare('seated',key,a,B|F|dict(list(J.items())[:n]))
        t=a.copy();t[4 if s==1 else 1]+=s*360
        compare('approach',key,t,B|F)
    for r in data:
        if r['group']in [g,g+'gate']:
            a=F[r['key']].copy();a[4 if s==1 else 1]+=s*(255 if r['group']==g else 360)
            compare('withdraw',r['key'],a,J)
    haul=rows('handling')
    for key in ('primary','catch'):
        # Contact-only static polygon in tray footprint. Adjacent native bed if still under tray.
        for j in range(256):
          for error in [-2,2]:
            cg=next(r for r in haul if r['case']==c and r['group']==g and r['travel_mm']=='0')
            u=float(cg['cart_cg'])+j
            v=sum(float(r['kg'])*(F[r['key']][0]+F[r['key']][3])/2 for r in data if r['group']==g)/float(cg['kg'])+error
            f=49 if key=='primary'else 83
            loss.append(dict(station=tag,remaining=key,offset=error,mm=j,fore_aft_halfspan=f,fore_aft_margin=f-abs(v),lateral_margin=min(u-175-j,edge+268-u),transfer_gap=2,
                  first_drop_mm=.5 if key=='catch'else 0,foundation_qualified=0))
    a=cq.Compound.makeCompound([box(t)for t in J.values()])
    fn=str(P/'cad'/('fixture-'+tag+'.step'));a.exportStep(fn)
    assert len(cq.importers.importStep(fn).val().Solids())==len(J)
write('external',meta);write('clearance',probes);write('support',loss)
print('Fixture',len(meta),sum(q['pairs']for q in probes),sum(q['conflicts']for q in probes),min(q['fore_aft_margin']for q in loss),min(q['lateral_margin']for q in loss))
for t in [v for v in probes if v['conflicts']][:4]:print(t)
