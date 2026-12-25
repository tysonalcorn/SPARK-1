"""Tessellate the actual review assembly for the local orthographic art plates."""
from review import load, D
import numpy as np, sys, csv
from pathlib import Path
def cache(dest):
    a,b,_=load()
    dest.mkdir(exist_ok=True,parents=True)
    # Group indexed triangles with no copied mesh assets.
    with open(dest/'triangles.dat','wb')as stream,open(dest/'parts.csv','w',newline='')as index:
        w=csv.writer(index);w.writerow(['part','source','color','count'])
        for i,(k,(q,r)) in enumerate((a|b).items(),1):
            v,f=q.tessellate(.075,.15)
            tri=np.asarray([p.toTuple()for p in v],dtype='<f4')[np.asarray(f)]
            tri.tofile(stream)
            w.writerow([k,r.get('module','head'),r.get('color',''),len(f)])
            if i%250==0:print('tessellation',i,flush=True)
        print('completed',i)
if __name__=='__main__':cache(Path(sys.argv[1]))
