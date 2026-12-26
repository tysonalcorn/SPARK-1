# SPDX-License-Identifier: MIT
"""Optional replay of the new caster first moments. CadQuery 2.7.0."""
import cadquery as cq, csv, zipfile,io,hashlib,sys
from pathlib import Path
p=Path(__file__).resolve().parent
b=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(b).hexdigest()=='aa139e0e6d8a232063617ac9b8ad2ead8b59a4d5d87a51971a54a4bb09a51339'
z=zipfile.ZipFile(io.BytesIO(b))
names=z.read('order.txt').decode().splitlines()
parts=dict(zip(names,cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
rows=list(csv.DictReader(io.StringIO(z.read('render.csv').decode())))
assert names==[r['id'] for r in rows]
with open(p/'caster.csv','w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['id','material','kg','x','y','z','release'])
    for r in rows:
        k=r['id'];shape=parts[k];t=r['group']
        if t=='P30':
            same=[parts[s['id']] for s in rows if s['group']==t and s['id'].split('_')[:3]==k.split('_')[:3]]
            m=.426*shape.Volume()/sum(x.Volume()for x in same)
        else:
            m=float(r['g_whole_caster_on_tread_row'])/1000
            assert abs(m-shape.Volume()*1e-6*dict(Al=2.7,steel=7.85)[t])<.00000051
        writer.writerow([k,t,round(m,10),*[round(v,5) for v in shape.Center().toTuple()],0])
