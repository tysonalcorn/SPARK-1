"""Offline plane cuts through four coupon STLs. No extrusion model or machine output."""
from pathlib import Path
from zipfile import ZipFile
import csv
import sys
import numpy as np
from scipy.ndimage import binary_dilation, label

if not __debug__:
    raise RuntimeError('Keep assertions enabled')
here=Path(__file__).resolve().parent
step=.1
dz=.2
yy,xx=np.mgrid[-2:3,-2:3]
disk=(xx*xx+yy*yy<=4)


def plane(tri,z,x,y):
    # Lower-inclusive half-open edge convention. No artificial support under a bridge.
    ids=(np.min(tri[:,:,2],axis=1)<=z)&(np.max(tri[:,:,2],axis=1)>z)
    t=tri[ids]
    rolled=np.roll(t,-1,axis=1)
    cut=(t[:,:,2]<=z)!=(rolled[:,:,2]<=z)
    assert np.all(cut.sum(axis=1)==2)
    u=t[cut]
    v=rolled[cut]
    pts=u+(v-u)*((z-u[:,2])/(v[:,2]-u[:,2]))[:,None]
    a,b=pts[0::2],pts[1::2]
    out=np.zeros((len(y),len(x)),bool)
    row,id1=np.nonzero((a[None,:,1]<=y[:,None])!=(b[None,:,1]<=y[:,None]))
    q=a[id1]
    d=b[id1]-q
    intercept=q[:,0]+(y[row]-q[:,1])*d[:,0]/d[:,1]
    order=np.lexsort((intercept,row))
    assert np.all(row[order][0::2]==row[order][1::2])
    st,ed=np.searchsorted(x,intercept[order]).reshape(-1,2).T
    for j,l,r in zip(row[order][0::2],st,ed,strict=True):
        out[j,l:r]=True
    return out


def run(out):
    rows=[]
    with ZipFile(here/'cad/trials.zip') as z:
        for f in sorted(z.namelist()):
            t=np.frombuffer(z.read(f),dtype=[('normal','<f4',3),('v','<f4',(3,3)),('end','<u2')],offset=84)['v'].astype(float)
            lo,hi=t.min(axis=(0,1)),t.max(axis=(0,1))
            x,y=[np.arange(lo[i]+step/2,hi[i],step) for i in range(2)]
            prior=None
            whole=0
            start=len(rows)
            for z0 in np.arange(dz/2,hi[2],dz):
                mask=plane(t,z0,x,y)
                whole+=int(mask.sum())
                backed=np.ones_like(mask) if prior is None else binary_dilation(prior,disk)
                gap=mask&~backed
                comp,n=label(mask)
                floating=n-len(set(comp[mask&backed]))
                rows.append(dict(mesh=f,z_mm=round(z0,2),slice_mm2=round(mask.sum()*step**2,2),
                    outside_prior_mm2=round(gap.sum()*step**2,2),components=n,isolated=floating))
                prior=mask
            signed=(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])*t[:,0]).sum()/6
            assert abs(whole*step**2*dz/signed-1)<.03
            group=rows[start:]
            print(f,len(group),'Z sections',sum(r['outside_prior_mm2']>0 for r in group),'flagged, peak',
                max(r['outside_prior_mm2']for r in group),'isolated',sum(r['isolated'] for r in group),flush=True)
    out.mkdir(exist_ok=True,parents=True)
    with (out/'sections.csv').open('w',newline='') as s:
        w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__=='__main__':
    run(Path(sys.argv[1]))
