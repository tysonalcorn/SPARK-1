"""Cross-check the isolated G42 receiver opening against S30 tray, arm, electronics and lower skin."""
from vehicle import *
q=readorder(D/'paired-body.zip');R={r['id']:r['group']for r in read(D/'paired-index.csv')}
z=zipfile.ZipFile(Path(sys.argv[1])/'SPARK-1-G42-frozen.zip')
g={'G42-'+r['id']:v for r,v in zip(table(z,'studies/g42/results/adapter.csv'),zsol(z,'studies/g42/results/Envelope.zip'),strict=True)}
A={k:v for k,v in q.items() if R[k] in ('08-shell','04-systems','05-tray','06-arm') and bb(v)[5]>470 and bb(v)[2]<680}|g
C=[(r['pack'],*[float(r[j])for j in ('L','W','H')])for r in read(D/'box-inputs.csv')]
C.append(('space-only',240.,160.,145.))
o=[];s=[]
for (label,l,w,h0),a,travel in product(C,[0,3],[0,500,-500]):
    geom=box(-l/2-a+min(0,travel),-w/2-a,480-a,l/2+a+max(0,travel),w/2+a,480+h0+a)
    stage=f'{label} g{a} X{travel}'
    test(o,stage,label,geom,A)
    hits=Counter(R.get(j.split('=')[0],'adapter') for j in o[-1]['objects'].split())
    s.append(dict(tag=label,expansion=a,translation=travel,hits=sum(hits.values()),systems=hits['04-systems'],tray=hits['05-tray'],shell=hits['08-shell'],arm=hits['06-arm'],adapter=hits['adapter'],release=0))
    print(stage,s[-1]['hits'],hits,flush=True)
save('path',s);save('path-pairs',o)

