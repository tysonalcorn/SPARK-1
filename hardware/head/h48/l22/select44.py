"""Read original S44 study add-ons. Use only the geometry of the pinned local snapshot."""
from model import *
import core as C
retire=set(original)-set(R)
C.save('s44-retire',[dict(id=k,release=0)for k in sorted(retire)])
C.save('s44-new',list(meta.values()))
C.export('s44-preview',N)
print('S44 preview',len(N),len(retire),list(N)[-13:])
