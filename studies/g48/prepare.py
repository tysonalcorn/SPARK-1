# SPDX-License-Identifier: MIT
from hull import *
import pickle
def prep():
    v={k:t for k,t in prior('vehicle').items() if not changed(k)}
    assert len(v)==1974
    export('remain',v)
    study('common',v)
    with (out/'preview.cache').open('wb')as f:
        for k,t in v.items():
            a,b=t.tessellate(.15,.28)
            pickle.dump((k,np.asarray([u.toTuple()for u in a]),np.asarray(b,dtype=np.int32)),f,protocol=4)
    print('ready',len(v))
if __name__=='__main__':prep()
