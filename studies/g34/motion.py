"""Planar fit probes using moving S30 solids. No commanded motion."""
from math import acos, radians, degrees, atan2, hypot, sin, cos
import cadquery as cq
import numpy as np
from model import S,E,W,angle,around,uv,rot,group,collision,bounds,extent,box,save

home=np.array([-115.,10.,-76.])
axes=(S,E,W)
G=("upper","fore","hand")
BUTTON=450.
Y=-277.5


def pivot(v):
    e=S+315*uv(v[0])
    w=e+305*uv(v[1])
    return S,e,w


def solve(x,z):
    # Centre of the leading 9 x 8 mm land of the upper parked finger.
    v=np.array([x-136,z-32])-S
    c=(v@v-315**2-305**2)/(2*315*305)
    if abs(c)>1:
        raise ValueError((x,z,c))
    diff=acos(c)
    a=angle(v)-degrees(atan2(305*sin(diff),315+305*cos(diff)))
    return np.array([a,a+degrees(diff),0.])


def path(z):
    # Keep the hand back as it rises. An unrestricted angle blend can hit
    # the wall before reaching the taller station.
    ready=solve(BUTTON-45,1067)
    seq=[("unfold", home+(ready-home)*t) for t in np.linspace(0,1,51)]
    if z!=1067:
        seq += [("rise",solve(405,h)) for h in np.linspace(1067,z,41)[1:]]
    seq += [("extend",solve(x,z))for x in np.linspace(BUTTON-45,BUTTON,16)[1:]]
    seq += [("press",solve(x,z))for x in np.linspace(BUTTON,BUTTON+3,7)[1:]]
    return seq


def moving(parts,v):
    ps=pivot(v)
    result={}
    for k,q in parts.items():
        g=group(k)
        if g in G:
            i=G.index(g)
            result[k]=around(q,axes[i],v[i]-home[i],ps[i])
    return result


def rects(parts):
    # Exact orientation at home, conservative local boxes on each link.
    # Transformed planar (XZ) rectangles and separate Y bounds.
    specs=[]
    for k,q in parts.items():
        g=group(k)
        if g=="fixed":
            if bounds[k][1]>-220 or bounds[k][5]<450:
                continue
            b=bounds[k]
            i=3
        else:
            i=G.index(g)
            b=extent(around(q,axes[i],-home[i],np.zeros(2)))
        specs.append((k,i,b))
    return specs


def boxes(specs,v):
    U=np.vstack([rot(j).T for j in [*v,0]]).reshape(4,2,2)
    shift=np.array([*pivot(v),(0.,0.)])
    B=np.stack([r[2] for r in specs])
    groups=np.array([r[1] for r in specs])
    C=(B[:,:3]+B[:,3:])/2
    R=(B[:,3:]-B[:,:3])/2
    c=np.einsum('pi,pij->pj',C[:,[0,2]],U[groups])+shift[groups]
    return c,R[:,[0,2]],U,groups,B


def near(specs,v):
    c,r,U,g,B=boxes(specs,v)
    for i in range(3):
        for j in range(i+1,4):
            a=np.where(g==i)[0]
            b=np.where(g==j)[0]
            a,b=np.meshgrid(a,b,indexing="ij")
            mask=(B[a,1]+1.e-5<B[b,4])&(B[b,1]+1.e-5<B[a,4])
            a,b=a[mask],b[mask]
            for d in np.vstack((U[i],U[j])):
                h=r[a]@np.abs(U[i]@d)+r[b]@np.abs(U[j]@d)
                good=np.abs((c[a]-c[b])@d)<h-1.e-5
                a,b=a[good],b[good]
            for ia,ib in zip(a,b):
                yield specs[ia][0],specs[ib][0]
