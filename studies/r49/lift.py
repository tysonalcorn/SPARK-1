"""L23 lift checks and probe sensitivity against actual assembly. Offline only."""
from cad import *
v=A()
m={clean(r['id']):r['group']for r in table('L21-mass.csv')}
shell=['J23_shell'+str(i) for i in range(4)]
fixed={n:s for n,s in v.items()if clean(n)!='crown' and m.get(clean(n))!='upper'and not clean(n).startswith(('split','J23_high','J23_low'))and n not in shell}
b={k:bounds(t)for k,t in v.items()}
pool={n:t for n,t in fixed.items()if b[n][5]>=893.99}
print('2013 solids, staged fixed',len(fixed),'relevant above Z894',len(pool))
checks=[]
for z in [0,2,8,17,25,35,46,62,80,95,120]:
 for i,h in enumerate(shell):
  t=v[h].translate((0,0,z))
  box=bounds(t)
  for k,p in pool.items():
   if ov(box,b[k]):checks.append((z,i,k,vol(t.intersect(p))))
save('lift.csv','height sector contact overlap_mm3',checks)
print('External pairs',len(checks),'hits',sum(r[-1]>1e-4 for r in checks),'max overlap',max(r[-1]for r in checks))
print('Seam distances',[(i,j,round(v[shell[i]].distance(v[shell[j]]),6))for i,j in itertools.combinations(range(4),2)])
for i in [0,1]:
 h=v[shell[i]]
 post=v['J23_boss'+str(i)]
 print('shell/post staged distances',i,[(z,round(h.translate((0,0,z)).distance(post),5))for z in (0,8,27,28,29)])
# Common shift preserves the internal seams.
errors=[]
for x,y in [(0.01,0),(0.10,0),(0,0.1),(-0.1,0),(0,-0.1)]:
 for dz in [0,8,20,28,29]:
  bad=[]
  for i in range(4):
   item=v[shell[i]].translate((x,y,dz))
   val=touch(item,v['J23_boss'+str(i)])
   if val>1e-4:bad.append((i,round(val,6)))
  errors.append([x,y,dz,len(bad),str(bad)])
save('lift-offset.csv','dx dy lift_mm hits post_overlap_mm3',errors)
print('Common carriage shift, external boss conflicts',errors[:5])
for i in (0,1):
 print('Adjacent seam lift on',i,[(gap,round(touch(v[shell[i]].translate((0,0,gap)),v[shell[1-i]]),5))for gap in (.28,.30,.39,.40,.41,.50,1)])
test=[]
for z,d in [(979.55,2),(979.7,1.6),(979.7,1.98),(979.7,2.02)]:
 for ang in (0,30,90,180):
  q=cq.Solid.makeCylinder(d/2,410-41.5,(41.5,0,z),(1,0,0)).rotate((0,0,0),(0,0,1),ang)
  box=bounds(q)
  hits={k:vol(q.intersect(t))for k,t in v.items()if ov(box,b[k])}
  inner=hits.pop('inner_clamp',0)
  obstacles=[k for k,vv in hits.items()if vv>1e-5]
  test.append([d,z,ang,round(inner,5),len(obstacles),','.join(obstacles)])
save('challenge.csv','diameter_mm Z_mm heading_deg inner_hit_mm3 obstructions parts',test)
print('Probe results',test)

