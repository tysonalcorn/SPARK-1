"""Body sensor aperture study. Only ideal rays through static CAD. No input from sensors."""
from model import *
from math import radians, cos, sin, tan, degrees, atan, hypot
from collections import Counter
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Dir, gp_Lin, gp_Pnt


def run(dest):
    dest.mkdir(exist_ok=True,parents=True)
    body,change=staged(HERE/'cad')
    objs=body|change
    assert np.allclose(bb(body['IO14_C1']),[-241.8,-27.8,608,-186.2,27.8,649.3])
    assert np.allclose(bb(body['IO14_D455']),[-214.6,-62,701.5,-188.6,62,730.5])
    ids=[k for k in objs if k!='H9_GL_guard_PC' and not (k.startswith('G25_') and k.endswith(('_tool','_sweep')))]
    geom={r['id']:np.fromstring(r['bounds_mm'],sep=' ')for r in rows(HERE.parent/'l8/review/positions.csv')}
    b=np.array([geom[k] if k in geom else bb(objs[k])for k in ids])
    ready={}
    def test(origin,v,skip,low=.0001):
        p=np.array(origin)
        u=np.array(v,dtype=float)/np.linalg.norm(v)
        inv=1/np.where(abs(u)>1e-14,u,1e-14)
        d1=(b[:,:3]-.001-p)*inv
        d2=(b[:,3:]+.001-p)*inv
        mask=np.maximum(np.minimum(d1,d2).max(axis=1),low)<=np.minimum(np.maximum(d1,d2).min(axis=1),2000)
        hits=[]
        for i in np.where(mask)[0]:
            name=ids[i]
            if name in skip: continue
            if name not in ready:
                g=IntCurvesFace_ShapeIntersector()
                g.Load(objs[name].wrapped,1e-6)
                ready[name]=g
            g=ready[name]
            g.Perform(gp_Lin(gp_Pnt(*origin),gp_Dir(*u)),low,2000.)
            assert g.IsDone()
            if g.NbPnt():
                hits.append((min(g.WParameter(n+1)for n in range(g.NbPnt())),name))
        dist,first=min(hits,default=(None,'-'))
        return dict(first=first,mm='' if dist is None else round(dist,3))
    c=[]
    for z in (635.8,637.8,639.8):
        for a in range(360):
            c.append(dict(z=z,azimuth_deg=a,**test((-214,0,z),(cos(radians(a)),sin(radians(a)),0),{'IO14_C1'})))
        blocked=[r['azimuth_deg']for r in c if r['z']==z and r['first']!='-']
        spans=[]
        for i in blocked:
            if not spans or i>spans[-1][-1]+1:spans.append([i,i])
            else:spans[-1][-1]=i
        print('C1',z,len(blocked),spans,Counter(i['first'] for i in c if i['z']==z),flush=True)
    emit(dest/'laser.csv',c)
    d=[]
    for label,y,h,w in [('left',-47.5,87,58),('right',47.5,87,58),('color_center_proxy',0,90,65)]:
        for face,omit in [(-1,False),(-1,True),(1,False)]:
            origin=(-214.6 if face==-1 else -188.6,y,716.)
            for i in range(-16,17):
                for j in range(-9,10):
                    v=(face,i/16*tan(radians(h/2)),j/9*tan(radians(w/2)))
                    skip={'IO14_D455','IO14_S_shutter'} if omit else {'IO14_D455'}
                    d.append(dict(source=label,direction_X=face,omitted_shutter=int(omit),column=i,row=j,**test(origin,v,skip)))
            print('D455',label,face,omit,Counter(r['first']for r in d[-627:]).most_common(5),flush=True)
    emit(dest/'depth.csv',d)
    # Test only the outer field beyond the L8 optical screen, open target. No pose motion.
    outer=[]
    for yaw in [-10,0,10]:
        for tilt in [-10,0,10]:
            a,e=radians(yaw),radians(tilt)
            def turn(x,y,z):
                u=x*cos(e)-z*sin(e)
                return np.array([u*cos(a)-y*sin(a),u*sin(a)+y*cos(a),x*sin(e)+z*cos(e)])
            origin=np.array([137,0,1054.7])+turn(35.5,0,0)
            for i in range(-8,9):
                for j in range(-4,5):
                    v=turn(1,i/8*tan(radians(52.5)),j*9/64*tan(radians(52.5)))
                    outer.append(dict(yaw=yaw,tilt=tilt,column=i,row=j,**test(origin,v,set(),80)))
    emit(dest/'outer.csv',outer)
    print('external',Counter(r['first']for r in outer),flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
