from model import *
import pickle
import numpy as np
def mesh(v):
    pts,faces=v.tessellate(.06,.18)
    return np.array([p.toTuple()for p in pts],dtype=np.float32),np.array(faces,dtype=np.int32)
dest=Path(sys.argv[2]);dest.mkdir(exist_ok=True)
def store(tag,S):
    with (dest/(tag+'.pkl')).open('wb') as f:
        for k,v in S.items():
            pickle.dump((k,G.get(k,meta.get(k,{}).get('lot','neck')),*mesh(v)),f,protocol=4)
    print(tag,len(S),flush=True)
if len(sys.argv)==3:store('body',R)
store('cover',N)

