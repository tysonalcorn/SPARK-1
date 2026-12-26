# SPDX-License-Identifier: MIT
from hull import *
def study48():
    # Convex union of common unchanged skirt geometry with the newly built power bays.
    study('new',read_gauge('installed'))
    v=data('new_hull')+data('common_hull')
    xy=np.array([[float(r['x']),float(r['y'])]for r in v])
    save('G48_hull',[{k:x for k,x in v[i].items() if k!='release'}for i in ConvexHull(xy).vertices])
def path():
    doors=[];moves=[];mins=[];supports=[]
    for model in ['S47','G47','G48']:
        p=np.array([[float(r['x'])+13,float(r['y'])] for r in data(model+'_hull')])
        def pose(angle):
            a=radians(angle)
            b=p@np.array([[cos(a),sin(a)],[-sin(a),cos(a)]])
            return *b.min(axis=0),*b.max(axis=0)
        for sweep in [90,180,360]:
            y=np.array([pose(a/4)for a in range(4*sweep+1)])
            x0,y0=y[:,:2].min(axis=0);x1,y1=y[:,2:].max(axis=0)
            rad=np.linalg.norm(p,axis=1).max()
            moves.append(dict(model=model,turn=sweep,x0=x0,x1=x1,y0=y0,y1=y1,
             left_to_right=y1-y0,turn_box=max(x1-x0,y1-y0),centered=2*rad,with25=2*rad+50,
             mm36=914.4-(y1-y0+50),mm48=1219.2-(y1-y0+50)))
        for yaw in [0,-2,2,-5,5,-10,10,-15,15]:
            x,y,X,Y=pose(yaw)
            # projected sweep is across the clear aperture, base follows wall-normal path with constant heading error
            for W,theta,trim in product([762,812.8,863.6,914.4],[90,88,85],[0,70]):
                # closed leaf extent includes hinge shift. At 90 deg with zero hardware, remaining clear equals W.
                t=44.45;a=radians(theta);effective=W+t/2-(W+t/2)*cos(a)-(t/2+trim)*sin(a)
                lo= W/2-effective;hi=W/2
                dr=(lo+hi-y-Y)/2
                room=(effective-(Y-y))/2
                doors.append(dict(model=model,yaw=yaw,W=W,opening=theta,projection=trim,clear=effective,width=Y-y,center_bias=dr,
                    straight_heading=room-25-.5*(X-x+100)*abs(math.tan(radians(yaw))),side=room,after25=room-25,unbiased=min(y-lo,hi-Y),allowed=int(room>=25),
                    straight_s=(X-x+100+50)/60,full_leaf_s=(X-x+(W+t/2)*sin(a)+50)/60))
        for angle in [0,5,10]:
            xx=[r for r in doors if r['model']==model and r['W']==812.8 and r['opening']==90 and abs(r['yaw'])<=angle and r['projection']==0]
            a=max(r['center_bias']-r['side']for r in xx);b=min(r['center_bias']+r['side']for r in xx)
            mins.append(dict(model=model,abs_yaw=angle,bias=(a+b)/2,side=(b-a)/2,margin25=(b-a)/2-25,minimum_for25=812.8-b+a+50))
        # 0.25 degree interpolation bound using arc length. Use actual sampled yaw, keep 2 mm geometric reserve.
        for h,g in product([0,3,6.35],[12.7,20,31.75]):
            r=67.5
            sag=r-(r*r-(g/2)**2)**.5
            heights=h+sag
            supports.append(dict(model=model,level=h,gap=g,estimated_sag=sag,challenge=heights,
                gravity_lever=(135*heights-heights**2)**.5 if heights<r else ''))
    save('aperture',doors);save('turn',moves);save('fixed_track',mins);save('gap',supports)
if __name__=='__main__':study48();path()
