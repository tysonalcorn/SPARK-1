"""Tool bodies swept axially through installation. Later counterexamples are deliberate."""
from core import *
from collections import Counter
S=unpack('S43')
T=unpack('head')
r={a['id']:a['group']for a in csv.DictReader(open('mass.csv'))}
body={k:q for k,q in S.items()if not k.startswith(('L20-','S43-spine'))}
posts={k:q for k,q in body.items()if '-U24_neck' in k}
openframe={k:q for k,q in body.items()if k not in posts and bb(q)[5]>805}
assert len(posts)==6
rails={k:q for k,q in T.items()if r[k]in('support','collar foot')}
out=[]
def chk(phase,case,k,q,obs):
    y=[]
    for j,v in obs.items():
        if k==j or not overlap(bb(q),bb(v)):continue
        h=vol(q.intersect(v))
        if h>1e-5:y.append((j,h))
    out.append(dict(phase=phase,case=case,id=k,targets=len(obs)-int(k in obs),hits=len(y),details=' '.join('%s=%.5f'%(j,h)for j,h in y),release=0))
    if y and 'late' not in case:print(phase,case,k,y[:3],flush=True)
def access(k,q,obs,phase,invert=False):
    x,y,z,X,Y,Z=bb(q);x=(x+X)/2;y=(y+Y)/2
    sign=-1 if invert else 1;h=z if invert else Z
    a,b= (4.7,2.5)if k in posts else (4.48,2.25)if k.startswith('mount_M4') else (2.85,1.9) if k.startswith('lid_M3')else (4.5,3.5)
    # Circle covers the head from its seat outward. Shank follows final path.
    p=(870.5 if invert else 871.5 if k in posts else Z-(2.48 if k.startswith('mount_M4')else 3 if k.startswith('lid')else 5))
    def cyl(x1,x2,rad):return cz(x,y,*sorted([x1,x2]),rad)
    for tag,v in [('axial insertion',cyl(h if k.startswith('mount_M4')else p,h+sign*128,a)),('125 mm bit',cyl(h,h+sign*125,b)),('30 mm handle',cyl(h+sign*125,h+sign*220,15))]:
        chk(phase,tag,k,v,obs)
    if k.startswith('mount_M4'):chk(phase,'late diameter control',k,cyl(h,h+128,4.5),obs)
    chk(phase,'late bit',k,cyl(h,h+sign*125,b),body|T)
for k,q in rails.items():
    if k.startswith('stay_M5'):access(k,q,rails,'1 stay',True)
    for z in (.05,1,10,35,120,200):chk('2 rail load','rail sample '+str(z),k,q.translate((0,0,z)),openframe)
for k,q in posts.items():access(k,q,rails|body,'3 post')
installed=body|rails
for step,g in enumerate(['bridge','race','spinning hub','case','motor','spinning lid','spinning crown'],4):
    panel={k:q for k,q in T.items()if r[k]==g}
    installed|=panel
    for k,q in panel.items():
        if '_M' in k:access(k,q,installed,str(step)+' '+g)
        if k in ['base','rotor_hub','stator_seat','output_cap','crown','CRBF5515ATUU']:
            for shift in (.1,1,5,15,45,120):chk('feed',k+' '+str(shift),k,q.translate((0,0,shift)),{j:v for j,v in installed.items() if j not in panel})
for k,q in T.items():
    if k.startswith('G2_M3'):
        x,y,z,X,Y,Z=bb(q);s=1 if X>0 else -1;dist=max(abs(x),abs(X))
        chk('11 guard','slim bit',k,cx(*sym(s,dist,dist+110),(y+Y)/2,(z+Z)/2,1.6),body|T)
save('access',out)
print(len(out),Counter((v['phase'],v['case']) for v in out if v['hits']))
