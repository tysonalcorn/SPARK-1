"""Readback in assembly coordinates, +X toward the tray. Millimetres."""
import sys,csv,zipfile,io,math
from pathlib import Path
import numpy as np
import cadquery as cq
D=Path(__file__).resolve().parent/'results'
def read(f):
    with f.open()as st:return list(csv.DictReader(st))
def save(name,rows):
    with (D/(name+'.csv')).open('w')as f:
        wr=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        wr.writeheader()
        wr.writerows(rows)
def dim(q):
    b=q.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
rows=read(D/'installed.csv')
bounds=np.array([r['bounds'].split()for r in rows],float)
names=[r['id']for r in rows]
cq.Shape._bool_op.__defaults__=(False,)
with zipfile.ZipFile(D/'Fixed.zip')as a:
    body=dict(zip(names,cq.Shape.importBrep(io.BytesIO(a.read('assembly.brep'))).Solids(),strict=True))
assert len(body)==2233
