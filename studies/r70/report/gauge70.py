# SPDX-License-Identifier: MIT
"""Read-only CadQuery 2.7 check of the relative order of brake and backup contact."""
import csv,sys,io,math,re
from pathlib import Path
import cadquery as cq
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
cq.Shape._bool_op.__defaults__=(False,)
root=Path(__file__).resolve().parents[1]/'L47/studies/l47'
def rows(z):return list(csv.DictReader((root/(z+'.csv')).open()))
def pieces(file,index):
    data=(root/(file+'.step')).read_bytes()
    s=data.decode('ascii')
    assert s.count('ISO-10303-21;')==2 and 'Open CASCADE' in s[:500]
    assert not re.search('DOCUMENT_FILE|EXTERNAL_SOURCE|PERSON\\(|APPROVAL_PERSON|https?://|ATTACHMENT',s)
    step=STEPControl_Reader()
    assert step.ReadStream(file,io.BytesIO(data))==IFSelect_RetDone and step.TransferRoots()>0
    solids=cq.Shape.cast(step.OneShape()).Solids()
    rr=rows(index)
    assert len(solids)==len(rr)
    for a,p in zip(rr,solids):
        assert p.isValid()
        box=p.BoundingBox()
        ex=[box.xmin,box.ymin,box.zmin,box.xmax,box.ymax,box.zmax]
        assert max(abs(x-float(q))for x,q in zip(ex,a['bounds'].split()))<.01,(a['id'],ex,a['bounds'])
    print(file,len(rr),'valid, occurrence boxes matched')
    return dict(zip([r['id']for r in rr],solids))
s=pieces('support47','parts47')
d=pieces('drive47','drive47')
stem,brake,bridge=s['L47_stem'],d['A47_SL07'],s['L47_bridge']
def common(a,b):return sum(abs(x.Volume()) for x in a.intersect(b).Solids())
for mode,q,expect in [('centered',stem,0),('X +0.021 mm',stem.translate((.021,0,0)),.093),('X +0.5 mm',stem.translate((.5,0,0)),211.197),('0.02 deg',stem.rotate((0,0,950.5),(0,1,950.5),.02),3.543)]:
    m=common(q,brake)
    n=common(q,bridge)
    print(mode,'brake %.6f bridge %.6f mm^3'%(m,n))
    assert abs(m-expect)<.002 and abs(n)<1e-6

