# SPDX-License-Identifier: MIT
"""Optional R69G check. Rebuild project-authored L46 volumes in memory. Requires CadQuery 2.7."""
from pathlib import Path
import sys,hashlib,csv,os
import cadquery as cq
root=Path(sys.argv[1]).resolve()
os.chdir(root)
sys.path.insert(0,str(root))
import study46 as m
for r in csv.DictReader(open('origin46.csv')):
    if r['file']=='inputs_load44.csv': continue # load table unused by geometry
    assert hashlib.sha256(Path(r['file']).read_bytes()).hexdigest()==r['sha256']
s={k:cq.Shape.importBrep(k+'46.brep').Solids()[0]for k in ('R39','hanger')}
C,A,F,U=m.design46(s)
D,B=m.motor46(s)
for name,parts,n in [('cage46',C,113),('direct46',D,42)]:
    z=Path(name+'.step').read_bytes()
    assert z.isascii()and z.startswith(b'ISO-10303-21;') and z.strip().endswith(b'END-ISO-10303-21;')
    model=cq.importers.importStep(name+'.step').solids().vals()
    assert len(model)==len(parts)==n and list(parts)==Path(name+'.txt').read_text().splitlines()
    dv=[];dp=[]
    for p,q in zip(parts.values(),model):
        assert p.isValid() and q.isValid()
        dv.append(abs(p.Volume()-q.Volume()))
        dp.append(p.Center().sub(q.Center()).Length)
    print(name,n,'valid. Largest volume and centroid differences (mm3 and mm)',format(max(dv),'.6f'),format(max(dp),'.6f'))
    assert max(dv)<.005 and max(dp)<.001

