from neck import *
import pickle
zones=unpack('finish')
cs={'navy':'20355A','ivory':'F0E3CE','orange':'F77318','graphite':'131F2D','alloy':'8B9BAE'}
S=unpack('bench')
rows=[]
war={k.split('__')[0] for k in zones}
A={k:q for k,q in S.items()if k not in war and (k.startswith('J23_')or rear(k))}|read('rear')|zones
with open('delta.dat','wb')as f:
 for k,q in A.items():
    g='bench_lead'if k.startswith(('bench_cable','plug'))else 'bench' if rear(k)else 'shared'
    h=k.startswith(('J23_shell','J23_low','J23_high')) or (k.split('__')[0]in war and 'antenna'not in k)
    col=cs[k.split('__')[-1]]if '__'in k else '303A4B'if k.startswith('J23_')else '294A60'if k=='T_plate'else '5BB09D'if g=='bench_lead' else '456078'
    rows.append(dict(feature=k,root=k.split('__')[0],assembly=g,cover=int(h),colour=col,release=0))
    verts,faces=q.tessellate(.025,.105)
    xyz=np.array([v.toTuple()for v in verts],dtype='f')
    pickle.dump((k,g,h,col,xyz,np.array(faces,dtype='i')),f,protocol=5)
save('delta-index',rows)
