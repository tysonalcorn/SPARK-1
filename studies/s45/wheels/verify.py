"""W45 original caster envelope reconstruction and conditional spacer test in millimetres."""
import cadquery as c, csv, math, io,zipfile,hashlib,sys
from pathlib import Path
c.Shape._bool_op.__defaults__=(False,)
v=c.Vector
def z(r,a,b):return c.Solid.makeCylinder(r,b-a,v(0,0,a))
def y(r,a,b):return c.Solid.makeCylinder(r,b-a,v(36,a,50),v(0,1,0))
def hexagon(af,a,b):return c.Workplane('XY',origin=(0,0,a)).polygon(6,af*2/math.sqrt(3)).extrude(b-a).val()
a={}
def add(k,q,col,group='P30'):
 assert len(q.Solids())==1 and q.isValid(),k
 a[k]=q.Solids()[0],col,group

def place(q,x,y0):return (q if x>0 else q.rotate((0,0,0),(0,0,1),180)).translate((x,y0,0))
def table(name,rows):
 with open(name,'w') as f:
  w=csv.writer(f);w.writerows(rows)
stations=[(l+'_'+f,x,y0) for l,y0 in [('L',171),('R',-171)] for f,x in [('front',150),('back',-166)]]

def over(q,w,gap=0):
 b=q.BoundingBox();d=w.BoundingBox()
 return all(getattr(b,s+'max')+gap>getattr(d,s+'min') and getattr(d,s+'max')+gap>getattr(b,s+'min') for s in 'xyz')

source=Path(sys.argv[1] if len(sys.argv)>1 else '../../S44-QA/studies/s44/results/joint.zip')
assert hashlib.sha256(source.read_bytes()).hexdigest()=='51586dd4a6c9ff4ef7bf4905e25c723570558620aad062d41e1372ea74f0b2b0'
with zipfile.ZipFile(source) as base:
 D=dict(zip(base.read('order.txt').decode().splitlines(),c.Shape.importBrep(io.BytesIO(base.read('assembly.brep'))).Solids()))
drop=[i for i in D if i.startswith(tuple(str(m)+'-' for m in list(range(1786,1802)) if (m-1786)%4!=3))]
assert len(drop)==12 and len(D)==1964
Path('retire.txt').write_text('\n'.join(drop)+'\n')
for i in drop:del D[i]
D={k:q for k,q in D.items() if q.BoundingBox().zmin<300}
bars=[]
for s,x,y0 in stations:
 tests={'swivel':z(86,-205,137),'margin':z(88,-205,137),'adapter':z(23,137,141).fuse(z(15.9,141.5,169)).fuse(z(23,169,173)),'top_tool':z(6,173,295),'top_screw':z(9,173,235),'wrench':c.Solid.makeBox(104,30,8,v(-89,-15,111))}
 for h,q in tests.items():
  w=place(q,x,y0)
  for k,r in D.items():
   if over(r,w):
    vol=r.intersect(w).Volume()
    bars.append((s,h,k,round(vol,5)))
    if vol>.0001:print('block',bars[-1],flush=True)
table('fit.csv',[('station','check','neighbor','mm3')]+bars)
print('comparisons',len(bars))

