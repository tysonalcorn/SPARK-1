from common import *
# Use the two provisional items captured in EE46A and the two final rows plus their independent physical dimensions.
d=check(root/'inputs/SPARK-1-L24-G46.csv','0a4454449f9dacfe76ccc4292495593886c77c1890586552e7341fb8dc7449e1')
s={r['id']:r for r in csv.DictReader(io.StringIO(d.decode()))}
assert set(s)=={'rotor','K24_SL09_hub'}
early=check(root.parent/'SPARK-R49-independent-review/inputs/SPARK-1-EE46A-review.zip','e751afed8d9888c8adbcd3b400eb54d46b76571c01e33422e30b16bc3a7ed420')
a=zipfile.ZipFile(io.BytesIO(early)).read('hardware/electrical/ee46a/snapshot/centres.csv')
b=z.read('centres.csv')
assert sha256(a).hexdigest()=='2d64685902ac8296fbcb82b3a58c3d3d01771cc8d40466cbf43ea7a9df4bf959'
assert sha256(b).hexdigest()=='fe2f77e16da78422ba1cf6bc9ea47859e656e7324b860e6ef5c2def12807dbb6'
def rows(x):return {r['id']:r for r in csv.DictReader(io.StringIO(x.decode()))}
u,v=rows(a),rows(b)
assert len(v)==678 and set(u)==set(v) and [k for k in v if v[k]!=u[k]]==['rotor']
for k,r in s.items():
 assert r['early_g']==u[k]['g'] and r['final_g']==v[k]['g']
 assert abs(float(r['final_mm3'])-float(r['early_mm3'])-float(r['added_mm3']))<1e-6 and float(r['lost_mm3'])==0
print('Comparison mass IDs 678. Only changed row rotor.')
for axis in ('x','y','z'):
 m=lambda r:float(r['rotor']['g'])*float(r['rotor'][axis])
 q=(m(v)-m(u))/(float(v['rotor']['g'])-float(u['rotor']['g']))
 print('Band centroid',axis,q)
 assert abs(q-{'x':0,'y':0,'z':907.5}[axis])<1e-4
for mass,cz in [(103.0131265,339.7280445),(103.4431265,342.1817304)]:
 for hub in (0,.128153497):
  t=mass+.003685257-hub
  print('subtract hub',hub,'kg and Z',round(t,6),round((mass*cz+.003685257*907.5-hub*903.032811)/t,6))

