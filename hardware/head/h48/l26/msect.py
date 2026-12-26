from neck import *
import pickle
N=unpack('base');del N['drilled_plate']; N.update(unpack('link'))
P=box(-230,230,0,230,796,1050)
def part(k,q,c):
 q=q.intersect(P)
 if vol(q)<1e-6:return
 v,t=q.tessellate(.009,.065)
 pickle.dump((k,'cut',False,c,np.array([w.toTuple()for w in v],dtype='f'),np.array(t,dtype='i')),f,protocol=5)
with open('section.dat','wb')as f:
 for k,q in N.items():
    if k.startswith('L') or bb(q)[4]<=0:continue
    c='B5BFCA'
    if k in ('keeper_crown','load_pilot'):c='E98930'
    if k.startswith(('housing_seat','lower_jaw','upper_jaw','drilled_plate')):c='24A390'
    if k.startswith('80H'):c='203B66'
    if k.startswith('BFK'):c='934982'
    if k.startswith(('MSGA','brake_shaft')):c='F04823'
    if k.startswith('wheel'):c='D89646'
    if k.startswith('QS4'):c='0087B5'
    part(k,q,c)
