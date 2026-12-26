"""Independent late-access witnesses using unchanged public bodies and L30 replacement members."""
from coexist import parts
from service import *
p=Path(sys.argv[1])/'studies/r54/native'
stock=rows(p/'order.csv'); blocks={}
def shape(k):
 r=next(z for z in stock if z['id']==k)
 m=r['file']
 if m not in blocks:blocks[m]=cq.Shape.importBrep(str(p/m)).Solids()
 return blocks[m][int(r['solid_index'])]
hang=parts('hanger')
q=parts('panels')['T8_U2_front_R']
for dz in [0,.01,.05,.1,-.1,.6]:
 w=q.translate((.1,0,dz))
 print('front R, 0.1 outward, vertical mm, contact mm3 sleeve and live',dz,*[round(conflict(w,shape('AD_'+n)),6)for n in ['Lamp_sleeve','L934LID_live']])
for k in ['anchor0','anchor1']:
 x,y=hang[k].Center().toTuple()[:2]
 d=cq.Solid.makeCylinder(2.8,103,(x,y,700))
 print('straight axis, WB1 overlap',k,round(conflict(d,shape('E25_WB1')),6))
for k in ['E25_SR1','E25_SR2']:
 t=shape(k)
 print('nominal top and first contact offset predicted from Z mm',k,round(box(t)[5],3),round(box(hang['body_ME1221'])[2]-box(t)[5],4))
 for z in [34,36,38,39,40,43]:
  print(k,'drop mm, overlap mm3',z,round(conflict(hang['body_ME1221'].translate((0,0,-z)),t),5))
for sign in [-1,1]:
 for j in range(3):
  x,y,z,h,k,u=box(shape('U24_neck'+str(sign)+'_M5x16_'+str(j)))
  a,b=(x+h)/2,(y+k)/2
  angle=(180 if sign<0 else 0)+19*sign*(1 if b>0 else -1)
  bar=cq.Solid.makeBox(153,3.6,3,(0,-1.8,2)).rotate((0,0,0),(0,0,1),angle).translate((a,b,u))
  face='T8_U2_'+('rear_'if sign<0 else 'front_')+('L' if b>0 else 'R')
  panel=shape(face)if b>0 else parts('panels')[face]
  print('closed nominal 3.6 x 3 key arm at socket mm, panel, common volume mm3',a,b,face,round(conflict(bar,panel),5))
