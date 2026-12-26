"""L19 cradle case only. Check stage order against actual BREP."""
from packet import l
from peers import *
raw=l('G41-trial.zip')
ids=zread(raw).read('order.txt').decode().splitlines()
Q=group(ids,raw)
assert len(Q)==1137
frame={k:Q[k]for k in ids[:443]}
bridge={k:Q[k]for k in ids[-40:]}
crown=Q['L_crown_plate']
axes={}
for k,s in bridge.items():
 if k.startswith(('yoke_M5','shoe_M5')):
  x,y,z,X,Y,Z=bounds(s)
  axes[k]=cyl((x+X)/2,(y+Y)/2,Z,Z+120,7)
assert len(axes)==16
assert not check('early D7',axes,frame|bridge)
h=check('late versus crown alone',axes,{'crown':crown})
assert len(h)==16
under={k:q for k,q in bridge.items()if k.startswith('under_')}
assert len(under)==2
r=[['shift_mm','body','other','common_mm3','release']]
for dx in [-4.5,-4.38,-4.37,0,4.37,4.38,4.5]:
 hits=check('shoe displacement '+str(dx),{k:v.translate((dx,0,0))for k,v in under.items()},frame)
 r.extend([[dx,*k,round(v,7),0]for k,v in hits.items()])
save('head/limits',r)
# Display largest absolute clash without switching the W and C cases.
print('4.5 mm bound, hits',[(n[1],n[2],n[3])for n in r[1:]if abs(n[0])==4.5])
