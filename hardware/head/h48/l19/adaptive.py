"""Leverage adaptive volumes to distinguish rounded meshing from STEP translation changes."""
from core import *
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
def calc(q):
    p=GProp_GProps()
    BRepGProp.VolumeProperties_s(q.wrapped,p,1.e-8)
    return abs(p.Mass())
out=[]
for stem in ('G41-delta','yaw-reserves'):
    names=Path(stem+'.txt').read_text().splitlines()
    A=cq.Shape.importBrep(stem+'.brep').Solids()
    B=cq.importers.importStep(stem+'.step').val().Solids()
    for k,a,b in zip(names,A,B,strict=True):
        diff=abs(calc(a)-calc(b))
        assert a.isValid() and b.isValid()and diff<.001,(k,diff)
        out.append(dict(id=k,file=stem,abs_diff_mm3=round(diff,9),release=0))
print(len(out),max(r['abs_diff_mm3']for r in out))
save('adaptive',out)
