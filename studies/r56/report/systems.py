"""Compare S51 and G52. EE53 common basis."""
from tray import *
o=Path(sys.argv[3] if len(sys.argv)>3 else '../S51/studies/s51')/'out'
def kit(n):
 if not (o/(n+'.zip')).exists():return read(o/(n+'.brep'),(o/(n+'.txt')).read_text().splitlines())
 with zipfile.ZipFile(o/(n+'.zip'))as z:return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
v,j=build()
for k in ids(g/'support.csv'):del v[k]
r=Path(sys.argv[1])/'studies/r54/native'
for k in ('transverse_0','transverse_1'):
 t=next(s for s in rows(r/'order.csv')if s['id']==k)
 v[k]=cq.Shape.importBrep(str(r/t['file'])).Solids()[int(t['solid_index'])]
for k in ids(o/'omit.csv'):
 if not k.startswith(('Lbackup_', 'Rbackup_')):del v[k]
for k in j:v['E53_'+k]=v.pop(k)
for k in list(v):
 if k.startswith('H30_'):
  assert k[4:]not in v;v[k[4:]]=v.pop(k)
a=kit('sides')
a['U_aft_S51']=cq.Shape.importBrep(str(o.parent/'skin/U_aft_S51.brep')).Solids()[0]
print('added, valid',len(a),sum(int(q.isValid())for q in a.values()))
insert(v,a)
print('bridge locations Z',*[tuple(round(i,4)for i in box(v[k])[2::3])for k in ('bridge','E53_bridge')])
if (o/'option-EE53.zip').exists():
 u=kit('option-EE53')
 dif=sorted(k for k in u if k not in v or not valid(v[k],u[k]))
 print('archive',len(u),'id, bounds or volume differences',len(dif),dif[:6],sorted(v.keys()-u.keys())[:6])
 assert not dif and len(u)==len(v)
assert len(v)==2421
b={k:box(q)for k,q in v.items()}
print('width, length, height mm',*[round(max(u[i+3]for u in b.values())-min(u[i]for u in b.values()),4)for i in (1,0,2)])
def contacts(q):
 a=box(q)
 return sorted((k,round(vol,3))for k,t in b.items()if all(min(a[i+3],t[i+3])-max(a[i],t[i])>.00001 for i in range(3))and(vol:=conflict(v[k],q))>.0001)
for x in (63,127):
 for y in (-42,42):print('undertray driver',x,y,contacts(cq.Solid.makeCylinder(4.5,52,(x,y,185))))
print('EE53 relocated guard rectangle',contacts(cq.Solid.makeBox(312,94,153,(-201,172,431))))
