"""S45/G44 candidate update. Use MIT engineering-model sources only."""
from neck import *
import pickle
D=unpack('draft');C=unpack('dress')
m={q['id']:q['hex']for q in csv.DictReader(open('mix45/wheels/render.csv'))}
a=list(csv.DictReader(open('mix45/action.csv')))
G=set(q['id']for q in a if q['disposition']=='include')
obsolete=set(q['id']for q in a if q['disposition']=='replace')|set(Path('mix45/wheels/retire.txt').read_text().splitlines())|set(C)
rows=[]
save('obsolete',[dict(id=k,release=0) for k in sorted(obsolete)])
lights={}
for root,q in unpack('reliefs').items():
 k=root.split('__')[0]
 v=q.cut(box(130,288,-1.4,1.4,180,417))
 t=int(k.split('_')[-1])
 for z in [259,374]:v=v.cut(cx(265,275,t*65,z,2.7))
 if v.Solids():lights[root]=v
for k in ['cowl_-1','cowl_1']:
 print(k,sum(vol(q)for j,q in lights.items()if j.startswith(k+'__'))-vol(D[k]))
 assert abs(sum(vol(q)for j,q in lights.items()if j.startswith(k+'__'))-vol(D[k]))<.05
with open('final.dat','wb')as f:
 for k,q in ({j:v for j,v in D.items()if (j in m or j in G or j in C)and j not in ('cowl_-1','cowl_1')}|lights).items():
    col=m.get(k,'96A6B0')
    if k.startswith(('G28_E','G28_F','G44_body','G44_cuff','G44_USB')):col='203E5E'
    if k.startswith(('G28_U','G44_cheek','V25_dist','994-','995-','1446-','1447-')):col='F4E9D5'
    if k in ('G44_hi','G44_lo'):col='303D4D'
    if k in ('G44_cuff_line','trim_tray'):col='F67219'
    if k in ('G44_cuff_trim',):col='F4E9D5'
    if k.startswith('cowl_'):col=k.split('__')[-1]
    h=k in C or k.startswith(('cowl_','V25_dist','G44_cuff','G44_cheek'))
    rows.append(dict(id=k,finish=col,cover=int(h),release=0))
    v,t=q.tessellate(.025,.15)
    pickle.dump((k,'vehicle',h,col,np.array([w.toTuple()for w in v],dtype='f'),np.array(t,dtype='i')),f,protocol=5)
save('final-regions',rows)
print('fresh',len(rows))
