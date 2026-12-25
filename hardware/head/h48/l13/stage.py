"""Vertical staged cover removal using conservative swept solids. Detached by design only."""
from check import *
p,b,g,h,t=loadall(Path(sys.argv[1]))
# The entire part is bounded between a circular outer skin and a slab reaching out from its first joint.
# Each quadrant moves outside its neighbors' x and y half-spaces.
scene=Scene({k:q for k,q in p.items()if (k not in g or g[k]in ('fixed','stator') or k=='U13_turn') and not k.startswith(('U13_skin','U13_cover'))})
records=[]
for i,(a,d)in enumerate(corners(1)):
    def quarter(x,X,y,Y,z,Z):
        return box(*sorted([a*x,a*X]),*sorted([d*y,d*Y]),z,Z)
    shell=ring(158,152.95,894,1388).intersect(quarter(.39,159,.39,159,890,1390))
    # Bounded axial sweep of actual ring and attachment tabs.
    tab=quarter(39,72,57,68,877.7,1317)
    arm=quarter(46,65,66,80,894,1317)
    strut=rotated(box(86,154,-12,12,894,1317),52)
    if a<0:strut=strut.mirror('YZ')
    if d<0:strut=strut.mirror('XZ')
    parts=[shell,tab,arm,strut]
    for label,q in zip(['shell','foot','wing','strut'],parts):
        con=scene.check(q)
        records.append(dict(id=i,part=label,hits=len(con),names=' '.join(con),vol=round(sum(con.values()),5)))
    skin=h[f'U13_skin_{i}']
    for q in parts:skin=skin.cut(q)
    assert abs(skin.Volume())<1.e-4
emit(DOUT/'vertical.csv',records)
print('vertical hits',[r for r in records if r['hits']])
# Actual contact of each annulus. Count full face area, excluding tangencies.
land=[]
for i in range(4):
    tube=h[f'U13_tube_{i}']
    for k,z in [('bridge',-.1),('platform',.1)]:
        area=abs(overlap(tube.translate((0,0,z)),h['U13_'+k]))/.1
        land.append(dict(id=i,face=k,bearing_mm2=round(area,5),annulus_mm2=round(np.pi*(36-2.8**2),5)))
emit(DOUT/'lands.csv',land)
print(land)
