"""Any stationary heading. Necessary lateral contact width for a mock lever swing."""
from itertools import product, combinations
from math import radians, sin, cos, dist
from model import bounds, save


def run(out):
    low=min(bounds[k][1] for k in ("H27_finger1","H27_finger-1"))
    high=max(bounds[k][4] for k in ("H27_finger1","H27_finger-1"))
    w=high-low
    assert abs(w-38)<1.e-5
    rows=[]
    for label,sign in (("pull",-1),("push",1)):
        for angle in (60,70,75,80,85,87,88,89,90):
            determinants=[]
            lengths=[]
            for corners in product([710,830],[38,60],repeat=3):
                pts=[]
                for j,(r,d) in enumerate(zip(corners[::2],corners[1::2])):
                    t=radians(j*angle/2)
                    pts.append((-d*cos(t)+sign*r*sin(t), r*cos(t)+sign*d*sin(t)))
                a,b,c=pts
                # Twice signed triangle area. Multi-affine in six independent
                # coordinates, so its minimum is attained at a box corner.
                determinants.append(sign*((c[0]-a[0])*(b[1]-a[1])-
                                          (c[1]-a[1])*(b[0]-a[0])))
                # Each length is convex in these variables. Same vertex bound.
                lengths.extend(dist(u,v) for u,v in combinations(pts,2))
            # A triangle's minimum enclosing strip width is its least altitude.
            width=max(0.,min(determinants))/max(lengths)
            if angle==90:
                assert 112.311<width<112.312
            rows.append(dict(hand=label,angle=angle,corners=len(determinants),
                             min_signed_twice_mm2=round(min(determinants),5),
                             max_side_mm=round(max(lengths),6),strip_lower_mm=round(width,5),
                             finger_mm=round(w,5),extra_lower_mm=round(max(0,width-w),5),
                             result="impossible" if width>w else "unresolved"))
    save(out/"strip.csv",rows)
    return rows
