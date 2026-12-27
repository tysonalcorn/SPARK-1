# SPDX-License-Identifier: MIT
"""Verify R70 diagnostic-only STEP with CadQuery 2.7.0 and original local sources.
From the R70 study directory run python3 -B report/view70.py. No output models.
"""
from pathlib import Path
import io,sys,re
import cadquery as cq
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
root=Path(__file__).resolve().parents[1]
s=root/'S65/studies/s65'
sys.path.insert(0,str(s))
import tool as t
def read(path):
    buf=path.read_bytes()
    text=buf.decode('ascii')
    assert re.fullmatch(r"[A-Za-z0-9 #$'()*,+.\-:;=_{}\n]+",text)
    assert text.startswith("ISO-10303-21;\nHEADER;") and text.count("\nDATA;\n")==1 and text.endswith("ENDSEC;\nEND-ISO-10303-21;\n")
    obj=STEPControl_Reader()
    assert obj.ReadStream(path.name,io.BytesIO(buf))==IFSelect_RetDone and obj.TransferRoots()>0
    shapes=cq.Shape.cast(obj.OneShape()).Solids()
    assert all(x.isValid() for x in shapes)
    assert all(f.geomType() in {"PLANE","CYLINDER"} for shape in shapes for f in shape.Faces())
    return shapes
def check(name,ref):
    solids=read(s/'exchange'/(name+'.step'))
    assert len(solids)==len(ref)
    # Discover a one-to-one match by volume and bounding box. Test actual common volume.
    for key,p in ref.items():
        i=min(range(len(solids)),key=lambda i:sum(abs(j-k) for j,k in zip(t.b(p),t.b(solids[i])))+abs(p.Volume()-solids[i].Volume()))
        q=solids.pop(i)
        assert max(abs(j-k) for j,k in zip(t.b(p),t.b(q)))<.001,(key,name)
        assert abs(p.Volume()-q.Volume())<.001
        assert abs(t.common(p,q)-p.Volume())<.001,(key,name)
    print(name,len(ref),'one-to-one reconstructed solid matches')
base=t.mkcar()
lever=t.make(base)
check('lever',t.posed(lever))
check('bar',t.posed(t.make(base,True)))
for name,r,opening in [('capture',30,0),('release',0,12)]:
    q=t.posed(t.setgap(lever,opening),60,r,opening)
    q['gauge']=t.y(100,-40,0,12.5,120).rotate((0,0,0),(1,0,0),r).rotate((0,0,0),(0,0,1),60).translate((84,0,0))
    check(name,q)
brake,rail=read(root/'G69/studies/g69/results/conflict.step')
p=t.cy(176,-205.5,75,46.75,27).cut(t.cy(176,-206,75,10,28))
assert abs(t.common(p,brake)-p.Volume())<.001 and abs(brake.Volume()-p.Volume())<.001
a=t.common(p,rail)
assert abs(a-572.803)<.001,a
print('G69 right-front holding brake, overlap with rail %.3f mm^3'%a)

