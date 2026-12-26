# SPDX-License-Identifier: MIT
"""Conservative continuous distance between new G46 shoulder boxes and L25 driver capsules.
Arguments: G47 results, L25 archive, optional output directory. No credit for hands or supports.
"""
import csv,io,math,sys,zipfile,hashlib
from pathlib import Path
g=Path(sys.argv[1]); pack=Path(sys.argv[2])
d=Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).parent
rows=list(csv.DictReader((g/'parked.csv').read_text().splitlines()))
pins={r['name']:r['sha256']for r in csv.DictReader((d/'inputs.csv').read_text().splitlines())}
assert hashlib.sha256((g/'parked.csv').read_bytes()).hexdigest()==pins['parked.csv']
with zipfile.ZipFile(pack) as z,zipfile.ZipFile(io.BytesIO(z.read('S46.zip'))) as ref: orig=set(ref.read('order.txt').decode().splitlines())
added={r['id']:list(map(float,r['bounds'].split()))for r in rows if r['id'] not in orig}
# Exact closest approach between a finite line segment and axis-aligned box.
# Split wherever an axis crosses a box plane. On each interval minimize the squared distance.
def closest(start,v,length,box):
    def point(t,j):return start[j]+t*v[j]
    def dist(t):return math.sqrt(sum(max(0,box[j]-point(t,j),point(t,j)-box[j+3])**2 for j in range(3)))
    marks=[0,length]
    for j in range(3):
        if not v[j]:continue
        for bound in (box[j],box[j+3]):
            t=(bound-start[j])/v[j]
            if 0<t<length:marks.append(t)
    marks.sort();choices=marks.copy()
    for ta,tb in zip(marks,marks[1:]):
        mid=(ta+tb)*.5
        clamps=[max(box[j],min(box[j+3],point(mid,j))) for j in range(3)]
        active=[j for j in range(3) if point(mid,j)!=clamps[j]]
        a=sum(v[j]**2 for j in active)
        if a:
            t=sum((clamps[j]-start[j])*v[j] for j in active)/a
            if ta<t<tb:choices.append(t)
    return min((dist(t),t)for t in choices)
result=[]
for i,(sx,sy)in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
    for k,rad,y,z,x,L in [('central',math.atan2(111,76),6,923.8,146.1,169),('shoe0',math.radians(12),4.85,923.65,158,120),('shoe1',math.radians(34),4.85,923.65,158,120)]:
        v=(sx*math.cos(rad),sy*math.sin(rad),0)
        for side in [-1,1]:
            for part,dx,span,r in [('nose',0,33,3.85),('shank',33,L-33,3.1),('grip',L,72,12)]:
                start=((x+dx)*v[0]-side*y*v[1],(x+dx)*v[1]+side*y*v[0],z)
                dist,name,t=min((gap,key,p) for key,box in added.items() for gap,p in [closest(start,v,span,box)])
                result.append([i,k,side,part,len(added),name,round(t,4),round(dist-r-.001,4),0])
with (d/'driver-margins.csv').open('w',newline='')as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('quadrant station screw segment added_boxes closest_box at_mm conservative_gap_mm release'.split());w.writerows(result)
print(min(result,key=lambda r:r[7]))
print('new parts above 900mm',sum(b[5]>=900 for b in added.values()),'nearest along y',min((-b[4]-153,k)for k,b in added.items()if b[5]>=900))
