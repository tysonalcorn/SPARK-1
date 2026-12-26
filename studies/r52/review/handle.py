"""Independent parked handle classification and cover relief challenge."""
from host import *
import host
def upper():
 T=cad('S47-wide-D52')
 q=T['G44_USB_grip']
 print('USB grip bounds and volume vs four sections',bb(q),q.Volume(),12*12*8.5+26*24*20+28*30*8)
 sleeve=T['S25_sleeve'];key=T['H27_key']
 for n in ['G44_body','G46_lo','G46_hi']:
  print('handle distance at park from',n,T[n].distance(q))
 print('grip/sleeve distance at park',q.distance(sleeve))
 def shift(a,t):return a.rotate((-12.6,0,930),(-12.6,1,930),t)
 for t in [-3,-2,-1,-.5,0,.5,1,2]:
  actual=shift(T['G46_lo'],t)
  false=shift(q,t)
  print('deg, low jaw to fixed grip gap, low jaw vs sleeve, detached grip vs sleeve/key',t,round(actual.distance(q),4),round(vol(actual,sleeve),5),round(vol(false,sleeve),4),round(vol(false,key),4))
 lo=0.;hi=1.
 for _ in range(15):
  mid=(lo+hi)/2
  if vol(shift(T['G46_lo'],mid),sleeve)>.0001:hi=mid
  else:lo=mid
 print('first low jaw contact bracket degrees',lo,hi)
 lead=c.importers.importStep(str(e/'EE48-exit.step')).val().Solids()[-3]
 cover=T['Dfore_cover'];plate=T['D0deck']
 # Gauge only. Cut inherited EE48 slots into new S47 skin and plate, retaining current lip.
 mod=cover.cut(c.Solid.makeBox(26,180,18,(203,161,326)))
 deck=plate.cut(c.Solid.makeBox(24,25,5,(204,313,316)))
 print('what-if inherited clearances on revised skin, volume mm3 removed, islands, valid',cover.Volume()-mod.Volume(),len(mod.Solids()),mod.isValid(),plate.Volume()-deck.Volume())
 for x in [-2,0,2,3.1,4.1]:
  wire=lead.translate((x,0,0))
  a=[vol(mod.translate((0,j,0)),wire) for j in [0,1,5,12,20,30,45,60,80,140,165,180,200]]
  print('lead x offset, deck and cover max common volume',x,round(vol(deck,wire),5),round(max(a),5))
if __name__=='__main__':upper()
