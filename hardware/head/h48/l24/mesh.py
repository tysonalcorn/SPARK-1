"""Local CAD changes and longitudinal cut through the fitted study."""
from neck import *
import pickle
A=unpack('shield'); B=unpack('core24')
rows=[]
with open('l24.dat','wb')as f:
 def emit(k,q,g,h,c):
    if not q.Solids():return
    v,t=q.tessellate(.018,.092)
    rows.append(dict(id=k,group=g,skin=int(h),material=c,faces=len(t),release=0))
    pickle.dump((k,g,h,c,np.array([w.toTuple()for w in v],dtype='f'),np.array(t,dtype='i')),f,protocol=5)
 for k,q in A.items():
    if k.startswith('J24_door'):
        for z,Z,c in [(918,929,'20355A'),(929,932,'FB7615'),(932,963,'152334'),(963,965.1,'8B9BAE'),(965.1,976,'20355A')]:
            emit(k+str(z),q.intersect(box(-180,180,-180,180,z,Z)),'shared',True,c)
    else:emit(k,q,'shared',not k.startswith('J24_boss'),'20355A'if 'plinth'in k else '303D4D')
 for k,q in B.items():
    c='C2CAD2'
    if k in ('rotor','rotary_driver','inner_clamp'):c='D67431'
    if k in ('housing','outer_clamp','K24_backplate','Y_plate'):c='456078'
    if k=='K24_SL09_body':c='138783'
    if k=='K24_SL09_hub':c='E6B547'
    if k.startswith('TBM'):c='233E6C'
    emit(k,q,'vehicle',False,c)
    emit(k,q.intersect(box(-98,98,.03,98,776,986)),'cut',False,c)
 D=unpack('joint')
 for k,q in D.items():
    if k=='CRBS808VUU'or k.startswith(('outer_M3','inner_M4','mount_M4','fork','split')):
        emit(k,q.intersect(box(-98,98,.03,98,776,986)),'cut',False,'39A3B0' if k=='CRBS808VUU' else '344458')
 for k,q in read('route24').items():
    if 'full_OD'in k:continue
    emit(k,q.intersect(box(-98,98,.03,98,776,986)),'cut',False,'B84136'if k.startswith(('motor','SL09'))else '84945F')
save('mesh',rows)
