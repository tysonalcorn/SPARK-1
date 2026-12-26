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
gray='909BA4';rubber='545B60';metal='C3C8CB'
add('tread',c.Workplane('XY').moveTo(43,-16).lineTo(48,-16).threePointArc((50,0),(48,16)).lineTo(43,16).close().revolve(360,(0,0),(0,1)).val().translate((36,0,50)),rubber)
add('hub',y(43,-16,16).cut(y(5,-17,17)),gray)
add('pin',y(5,-26,26),'747A80')
add('race',z(21,135,137).cut(z(6.5,134,138)),metal)
add('fork_crown',z(29.5,121,135).cut(z(6.5,120,136)),gray)
for d in [-1,1]:
 def yd(r,a,b):return y(r,*sorted((d*a,d*b)))
 k='a' if d<0 else 'b'
 add(k+'_threadguard',yd(41,16.3,17.5).cut(yd(5,16,18)),gray)
 add(k+'_rim',yd(39,17.5,18).cut(yd(37,17,19)),'BAC2C8')
 add(k+'_ring',yd(30,17.5,18).cut(yd(29,17,19)),'717981')
 q=c.Workplane('XZ',origin=(0,26 if d>0 else -18.5,0)).moveTo(-12,121).lineTo(14,121).lineTo(49,55).threePointArc((36,36),(23,45)).lineTo(-11,110).close().extrude(7.5).val()
 q=c.Workplane(obj=q).edges('not |Y').fillet(1.2).val().cut(yd(5,18,27))
 add(k+'_fork',q,gray)
 add(k+'_bushing',yd(10,26,27.4).cut(yd(6.5,25,28)),'717981')
 add(k+'_cap',yd(6.5,26,28),metal)
add('spacer',z(23,137,141).cut(z(6.5,135,145)),metal,'Al')
add('hat',z(23,169,173).fuse(z(15.9,141.5,169)).cut(z(6.5,140,165)).cut(z(10.5,161,175)),metal,'Al')
add('screw',z(6,106,161).fuse(z(9,161,173)).cut(hexagon(10,167,174)),'757C83','steel')
add('nut',hexagon(18,110.2,121).cut(z(6,109,122)),metal,'steel')
W={};rows=[]
def place(q,x,y0):return (q if x>0 else q.rotate((0,0,0),(0,0,1),180)).translate((x,y0,0))
def table(name,rows):
 with open(name,'w') as f:
  w=csv.writer(f);w.writerows(rows)
stations=[(l+'_'+f,x,y0) for l,y0 in [('L',171),('R',-171)] for f,x in [('front',150),('back',-166)]]
for s,x,y0 in stations:
 for k,(q,col,t) in a.items():
  label='W45_'+s+'_'+k;W[label]=place(q,x,y0)
  grams=426 if k=='tread' else ('' if t=='P30' else round(q.Volume()*dict(Al=.0027,steel=.00785)[t],3))
  rows.append((label,col,t,grams))
table('render.csv',[('id','hex','group','g_whole_caster_on_tread_row')]+rows)
p=c.Compound.makeCompound(list(W.values()));buf=io.BytesIO();p.exportBrep(buf)
with zipfile.ZipFile('wheel.zip','w',zipfile.ZIP_DEFLATED) as out:
 out.writestr('order.txt','\n'.join(W)+'\n');out.writestr('assembly.brep',buf.getvalue());out.write('render.csv')
print('count, grams',len(W),sum(float(i[-1] or 0) for i in rows),flush=True)
p.exportStep('caster.step')
r=c.importers.importStep('caster.step').val()
assert len(r.Solids())==len(W) and r.isValid()
def over(q,w,gap=0):
 b=q.BoundingBox();d=w.BoundingBox()
 return all(getattr(b,s+'max')+gap>getattr(d,s+'min') and getattr(d,s+'max')+gap>getattr(b,s+'min') for s in 'xyz')
for k,(q,col,t) in a.items():
 for h,(w,_,_) in a.items():
  if k<h and over(q,w):
   b=q.intersect(w).Volume()
   if b>1e-5: print('internal',k,h,b)
 if t=='P30':assert q.cut(z(86.001,-1,137.001)).Volume()<.0001,k
print('internal done',flush=True)

