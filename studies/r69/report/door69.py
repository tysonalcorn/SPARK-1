# SPDX-License-Identifier: MIT
"""S64. Independent planar projection of the stowed host and linkage checks, all lengths in mm.
Supply the out folder. Optionally supply the exact R68 Pindex.csv to verify extents.
"""
from pathlib import Path
import csv,sys,hashlib,itertools,math
from math import cos,sin,radians,sqrt
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
def table(k):
    t=rows(Path(sys.argv[1])/(k+'.csv'))
    assert all(r['release']=='0' for r in t)
    return t
def check(x,y):assert abs(x-float(y))<1.e-5,(x,y)
bands=[(0,2050),(0,2400)]+[(h-d,h+d)for h in (863.6,930,1016,1219.2)for d in (12.5,16,35)]
def reduce(p):
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='c7c86c60a11dbbf0657ce2deb6eee7d100326379b568e9639016e9ea439175b2'
    v=rows(p);assert len(v)==2351
    out=[]
    for l,h in bands:
        parts=[x for x in v if float(x['z'])<h and float(x['Z'])>l]
        out.append([l,h,min(float(x['y'])for x in parts),max(float(x['Y'])for x in parts)])
    return out
def span(w,s,d,h,tool,t,e,pad):
    # Enumerate actual rectangular obstacle vertices, then project to the intercept x=0
    # of parallel lines at both limiting headings. No generated arm path is consumed.
    jamb=w/2+11
    radius=w+19.2
    c=cos(radians(s*d*t));a=sin(radians(s*d*t))
    left=[];right=[]
    def block(side,z,points):
        ylo,yhi=bounds[z]
        for angle in (-e,e):
            slope=math.tan(radians(angle))
            scale=math.hypot(1,slope)
            for x,y in points:
                if side>0:right.append(y-x*slope-(yhi+pad)*scale)
                else:left.append(y-x*slope+(pad-ylo)*scale)
    for sg in (-1,1):block(sg,(0,2400),[(x,sg*jamb) for x in (-95,95)])
    def rot(l,r,b,u,Z):
        block(s,Z,[(c*x+s*a*y,s*jamb+a*x-s*c*y)for x,y in itertools.product((l,r),(b,u))])
    rot(-22,22,0,radius,(0,2050))
    for face in (-1,1):
        if face<0 and tool=='bar':
            rot(-90,-22,.29*radius,.93*radius,(h-35,h+35))
        else:
            rot(90*face-12.5,90*face+12.5,radius-197.5,radius-52.5,(h-12.5,h+12.5))
            rot(56*face-34,56*face+34,radius-81,radius-49,(h-16,h+16))
    return max(left),min(right)
if __name__=='__main__':
    f=Path(__file__).with_name('extents69.csv')
    bounds={(float(r['z0']),float(r['z1'])):(float(r['ymin']),float(r['ymax'])) for r in rows(f)}
    if len(sys.argv)>2:assert bounds=={(l,h):(a,b)for l,h,a,b in reduce(Path(sys.argv[2]))}
    W=table('window');H=table('hold');A=table('opening')
    passed=0
    for r in W:
        w,s,d,h,t,e,p=map(float,[r[k] for k in ('clear_width','hinge','direction','height','leaf_deg','yaw_abs','pad')])
        lo,hi=span(w,s,d,h,r['tool'],t,e,p)
        check(lo,r['y0min']);check(hi,r['y0max']);check(hi-lo,r['span'])
        passed+=int(hi>lo)
    print('held screens',len(W),'positive',passed)
    assert len(H)==40 and all(int(r['positive']) and float(r['hi'])>float(r['lo']) for r in H)
    for r in H:
        check((float(r['end_x'])-float(r['start_x']))/60,r['seconds_at60'])
    for w in (812.8,914.4):
        dwell=[float(r['seconds_at60']) for r in H if float(r['clear_width'])==w]
        assert min(dwell)==max(dwell)
        print(f'{w} mm clear, transit {min(dwell):.3f} s, with assumed 2 s at each end {min(dwell)+4:.3f} s')
    for h in (863.6,930):
        bands90=[]
        for s in (1,-1):
            f=lambda t:span(812.8,s,1,h,'lever',t,2,25)
            bands90.append(f(90))
            l,r=80.,90.
            assert f(l)[1]<f(l)[0] and f(r)[1]>f(r)[0]
            for _ in range(36):
                mid=(l+r)/2;a,b=f(mid)
                if a<b:r=mid
                else:l=mid
            print(f'height {h}, hinge {s:+}, near-open zero-span boundary {r:.3f} deg, 90-deg intercepts {f(90)[0]:.3f} to {f(90)[1]:.3f} mm, 88-deg span {f(88)[1]-f(88)[0]:.3f} mm')
        separation=max(t[0]for t in bands90)-min(t[1]for t in bands90)
        assert separation>0
        print(f'no shared track at 90 degrees, separation {separation:.3f} mm')
    # The synthetic sweep requires the elbow to stay near the stowed angle during motion.
    good=[]
    for r in A:
        x=float(r['gripX']);z=float(r['height'])
        tip=174 if r['tool']=='lever' else 194
        def e(height):
            return math.degrees(math.acos(((height-930)**2+(x+12.6-tip)**2-315**2-305**2)/(2*315*305)))
        values=[e(z-k)for k in range(41 if tip==174 else 1)]
        out=max(abs(q-125) for q in values)>3.773
        assert int(out)==int(r['elbow_out'])
        if not out:good.append(r)
    occ=table('open_occ');rel=table('release_occ')
    assert {r['case'] for r in A}=={r['case'] for r in occ}
    assert all(float(r['volume_mm3'])>0 for r in occ+rel)
    print(len(good),'of',len(A),'admitted by elbow alone. Positive overlap records',len(occ),'opening and',len(rel),'after release')
    print('smallest witness volumes mm3',round(min(float(r['volume_mm3']) for r in occ),4),round(min(float(r['volume_mm3']) for r in rel),4))

