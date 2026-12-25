"""Inspection coupons and digital print checks only. No creation of machine instructions."""
from check import *
from collections import Counter
def make():
    h,t=loadnew()
    out={};checks=[]
    def add(k,q,method):
        q=one(q.clean())
        assert q.isValid()
        v,f=q.tessellate(.02,.1)
        pts=np.array([x.toTuple()for x in v])
        _,idx=np.unique(np.round(pts,5),axis=0,return_inverse=True)
        tri=idx.reshape(-1)[np.asarray(f)]
        edges=Counter((x,y)for u in tri for x,y in zip(u,np.roll(u,-1)))
        watertight=all(x!=y and num+edges[y,x]==2 for (x,y),num in edges.items())
        winding=all(num==edges[y,x]for (x,y),num in edges.items())
        a=np.ptp(pts,axis=0)
        angle=0
        if k.startswith('skin'):
            # Show barrel rim at Z0. Upper cosmetic lip faces the bed.
            q=q.rotate((0,0,0),(1,0,0),180)
            angle=180
        lo,mid,bot=bb(q)[:3]
        q=q.translate((128-a[0]/2-lo,128-a[1]/2-mid,-bot))
        d=bb(q)
        assert min(d[:2])>10 and max(d[3:5])<246 and abs(d[2])<.001
        out[k]=(q,'probe','PETG')
        checks.append(dict(id=k,what=method,rotate_x=angle,X=round(a[0],3),Y=round(a[1],3),Z=round(a[2],3),g_solid=round(q.Volume()*.00127,4),triangles=len(f),watertight=int(watertight),winding=int(winding)))
    for i in range(4):add('skin'+str(i),h['U13_skin_'+str(i)],'bed proxy')
    for st in ['pre','formed']:
        panel=box(-26,26,-9,9,-3,0)
        for x,af in [(-16,5.75),(0,5.85),(16,5.95)]:
            panel=panel.cut(cz(1.75,-4,1,x,0))
            if st=='pre':
                lip=cz(4.25,0,3.55,x,0).cut(mount.hexagon(af,4).translate((x,0,-.1)))
            else:
                lip=cz(4.25,0,3.25,x,0).cut(mount.hexagon(af,3).translate((x,0,-.30))).cut(cz(2.3,.3,4,x,0))
            panel=panel.fuse(lip)
        panel=panel.cut(cz(2,-4,1,-26,0))
        add(st,panel,'coupon only')
    mount.pack(out,DOUT/'trial.zip')
    emit(DOUT/'trial.csv',checks)
if __name__=='__main__':make()
