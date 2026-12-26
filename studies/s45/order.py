# SPDX-License-Identifier: MIT
"""L23 sector release versus a panels-first path. Loose-part support deliberately uncredited."""
from common import *
import sys
p=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(p).hexdigest()=='276931907bfc182dcfb18a54746f8bdf16283ee8863d16480d5de245a939583e'
A=load(p);bb={k:bbox(q)for k,q in A.items()}
pairs=[];tests=[]
def scan(op,k,q,obs,disp):
    box=bbox(q);hits=[];n=0
    for j in obs:
        if j==k or not near(box,bb[j]):continue
        v=common(q,A[j]);n+=1
        if v>.0001:hits.append(j)
        pairs.append([op,k,disp,j,round(v,5)])
    tests.append([op,k,disp,n,len(hits),' '.join(hits)])
def save0():
    wr('order','stage moving travel_mm checks hits obstacles',tests);wr('order-detail','stage moving travel_mm other mm3',pairs)
shell=[k for k in A if k.startswith(('994-','995-','1446-','1447-'))]
obs={k for k in A if bb[k][5]>752 and bb[k][2]<916}
for k in shell:
    name=norm(k)[3:];front='front' in k;sg=1 if front else -1
    # Split shell detail and captive hardware deliberately separate from the free-panel test.
    retain=[j for j in obs if j!=k and not ('T9_'+name in j and j.endswith(('_clip','_M3'))) and not norm(j).startswith(('S9_brow','S9_stripe','S9_slash','S9_indicator','S9_shadow'))]
    collar=[j for j in obs if j.startswith('J23_')]
    full=A[k];z=full.intersect(cq.Solid.makeBox(410,410,30,(-205,-205,889.00001)))
    for d in (0,1,4,8,16,32,64,120,195):
        # Withdraw parallel to the actual corner fastener first.
        v=(0,d,0) if k.endswith('_L') else (sg*d,0,0)
        scan('ledge vs neck',k,z.translate(v),collar,d)
        if d in [1,8,64,195]:scan('bare quadrant vs retained',k,full.translate(v),retain,d)
    save0()
for a,(x,y)in enumerate([(76,111),(-76,111),(-76,-111),(76,-111)]):
 k='J23_shell'+str(a);r=math.hypot(x,y)
 obstacle=[j for j in A if bb[j][5]>893.8 and bb[j][2]<979 and (j in shell or '-R9_'in j or 'G28_R_'in j or 'V25_'in j)]
 for d in (4,15,25,45,65,95,155):
    scan('collar vs ledges and shoulder',k,A[k].translate((x/r*d,y/r*d,0)),obstacle,d)
 save0()
for op in sorted(set(i[0]for i in tests)):
 rows=[i for i in tests if i[0]==op]
 print(op,len(rows),sum(i[4]>0 for i in rows),sorted(set(j for i in rows for j in i[5].split()))[:20])
