from verify import *
with zipfile.ZipFile(source) as base:
 D=dict(zip(base.read('order.txt').decode().splitlines(),c.Shape.importBrep(io.BytesIO(base.read('assembly.brep'))).Solids()))
for i in drop:del D[i]
with zipfile.ZipFile('wheel.zip') as app:
 A=dict(zip(app.read('order.txt').decode().splitlines(),c.Shape.importBrep(io.BytesIO(app.read('assembly.brep'))).Solids()))
rows=[];seen=[]
for s,x,y0 in stations:
 for h,q,skip in [
 ('direct_hat',z(23,169,220).fuse(z(15.9,141.5,169)),()),
 ('wrench_internal',c.Solid.makeBox(113,30,8,v(-98,-15,111)),('_nut','_screw')),
 ('wrench_outward',c.Solid.makeBox(380,30,8,v(-15,-15,111)),('_nut','_screw')),
 ('blade_extension',z(6,173,465),('_screw',))]:
  w=place(q,x,y0)
  for k,r in {**D,**A}.items():
   if k.startswith('W45_'+s) and (k.endswith(skip) or h=='direct_hat'): continue
   if over(r,w):
    vol=r.intersect(w).Volume();rows.append((s,h,k,round(vol,6)))
    if vol>.0001:print(rows[-1],flush=True)
table('tools.csv',[('station','gauge','part','mm3')]+rows)
print(len(rows))
