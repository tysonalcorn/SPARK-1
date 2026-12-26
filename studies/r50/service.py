"""S46 service study. Coordinates mm. No physical service authorization."""
from interface import *
d=model(s/'split/electrical-alternate.zip')
B={k:bb(v)for k,v in d.items()}
def hit(x,skip):
    b=bb(x)
    h={}
    for k in sorted(d):
        if k not in skip and near(b,B[k],1e-5):
            solids=x.intersect(d[k]).Solids()
            volume=sum(abs(i.Volume())for i in solids)
            if volume>1e-4:h[k]=(round(volume,5),round(min(bb(i)[2] for i in solids),4))
    return h
W=set(r['id']for r in rows(s/'results/electrical-map.csv'))
for k in 'LR':
    panels={n for n in d if n.startswith('W9_'+k+'_') and n.endswith(('sweep','crown','flash'))}
    for n in [k+'a_1290',k+'f_1290']:
        b=list(B[n]);b[5]+=106
        obs=hit(box(b),panels|W|{n})
        print(n,'first upward obstacles by lift mm',sorted((round(z-B[n][5],4),j)for j,(v,z)in obs.items())[:3])
        print(n,'with cable assembly retired',sorted(j for j in obs if not j.startswith(('S25_','S45_','S46_'))))
    for x in [-56,-26,42,72]:
        gauge=cq.Solid.makeCylinder(3.2,166,(x,146,171),(0,1,0))
        if k=='R':gauge=gauge.mirror('XZ')
        print(k,x,'M6 gauge blocked by',list(hit(gauge,panels|W)))
    for a in [k+'gland',k+'mates']:
        print(a,'nearest non-electrical surfaces',sorted((round(d[a].distance(d[n]),3),n)for n in d if n not in W and near(B[n],B[a],-40))[:4])
alloc={r['part']:r for r in rows(s/'results/electrical-delta.csv')}
A={r['key']:w for r,w in zip([r for r in rows(e/'tables/solids.csv')if r['case']=='A'],steplist(e/'cad/A.step'),strict=True)if r['key']in alloc}
outputs=[]
for n,t in A.items():
    match=max(abs(v-float(alloc[n][q])) for q,v in zip('xyz',t.Center().toTuple()))
    hits=hit(t,set())
    outputs.append((n,round(match,5),round(float(alloc[n]['signed_kg']),6),len(hits),'|'.join(j+'='+str(v)for j,(v,z)in hits.items())))
print('A gauges vs mass, maximum coordinate error mm',max(q[1] for q in outputs),'conflicts',sum(q[3]for q in outputs),'kg of blocked gauges',sum(q[2] for q in outputs if q[3]))
with open('controller-replay.csv','w')as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['A_gauge','ledger_offset_mm','mass_kg','blocked_pairs','S46D_interference_mm3'])
    w.writerows(outputs)
