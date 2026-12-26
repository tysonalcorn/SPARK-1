"""Check discrete placement and removal sequences at the S30 bare post pattern, including nominal and failed cases."""
from vehicle import *
q=readorder(D/'paired-body.zip');x={k:bb(v)for k,v in q.items()}
# Compare two sequences. Only top-down drive screws have a socket on the tool side.
m={r['id']:r['group']for r in read(D/'paired-index.csv')}
frame={k:v for k,v in q.items() if x[k][5]>=610 and m[k] in ('01-frame','06-arm') and '-U24_neck'not in k}
foot={k:v for k,v in q.items()if k.startswith(('S43-','L20-stay','L20-lower_bar'))}
head={k:v for k,v in q.items()if k.startswith('L20-')and k not in foot and 'lower_M5_'not in k}
screw={k:v for k,v in q.items()if '-U24_neck' in k}
assert len(screw)==6
out=[]
def path(label,part,fixed,zlist):
    for k,v in part.items():
        for d in zlist:
            b=x[k]+np.array([0,0,d,0,0,d])
            relevant={j:w for j,w in fixed.items()if j!=k and np.all(b[:3]<x[j][3:]+.001)and np.all(b[3:]>x[j][:3]-.001)}
            if not relevant:continue
            test(out,label+' '+str(d),k,v.translate((0,0,d)),relevant)
path('load foot',foot,frame,[0,.2,2,6,35,90,175,340])
path('crown upper',head,frame|foot|screw,[0,.15,1,5,6,10,15,35,60,125,250])
path('lower bars', {k:v for k,v in foot.items()if 'lower_bar' in k},frame|{k:v for k,v in foot.items()if 'lower_bar'not in k},[0,-1,-10,-50,-120,-220])
base={k:v for k,v in head.items()if k=='L20-base'}
dry={k:v for k,v in head.items()if k!='L20-base'and not k.startswith('L20-G2_')}
path('drive base alone',base,frame|foot|screw,[0,.1,1,3,10,50,120])
path('upper without guard hardware',dry,frame|foot|base|screw,[0,.15,1,6,10,25,60,150])
for k,v in q.items():
    if k.startswith('L20-lower_M5_'):
        a=x[k];u,t=(a[:2]+a[3:5])/2
        for diam in (4.65,7.5,16):
            test(out,'early driver above '+str(diam),k,cyl(u,t,904.71 if diam!=16 else 913,1130,diam),frame|foot|base|screw)
            if diam==4.65:test(out,'late from above',k,cyl(u,t,904.71,1130,diam),frame|foot|head|screw)
        test(out,'top screw arrival',k,cyl(u,t,899.71,1150,8.76).fuse(cyl(u,t,854.70,908,5)),frame|foot|base|screw)
        test(out,'wrong face below',k,cyl(u,t,640,859.69,8.76).fuse(cyl(u,t,850,904.7,5)),frame|foot|head)
for k,v in foot.items():
    if k.startswith('S43-pin'):
        test(out,'locator 0.10 shift',k,v.translate((.1,0,0)),{n:w for n,w in (head|foot).items()if n!=k and x[n][5]>=877 and x[n][2]<900})
save('neck-order',out)
print('sets',len(foot),len(frame),len(head),len(out))
counts(out)

