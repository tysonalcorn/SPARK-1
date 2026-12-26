"""R52 independent L26 inspection. Execute in report after extracting the exact source to ../L26."""
import io,math,zipfile,hashlib,csv
from pathlib import Path
import cadquery as c
from functools import cache
c.Shape._bool_op.__defaults__=(False,)
p=Path('../L26')
def rows(n):
 with (p/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def cad(n):
 with zipfile.ZipFile(p/(n+'.zip'))as z:
  ks=z.read('order.txt').decode().splitlines()
  return dict(zip(ks,c.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
@cache
def bb(s):
 b=s.BoundingBox()
 return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def vol(s,t):return sum(abs(o.Volume())for o in s.intersect(t).Solids())
def turn(q,a):return q.rotate((0,0,0),(0,0,1),a)
def rod(x,x2,r,y,z=923.8):return c.Solid.makeCylinder(r,x2-x,(x,y,z),(1,0,0))
def section(k,B,excepted=()):
 a=bb(k);out={}
 for n,v in B.items():
  if n in excepted:continue
  q=bb(v)
  if all(min(a[i+3],q[i+3])-max(a[i],q[i])>1e-6 for i in range(3)):
   u=vol(k,v)
   if u>1e-5:out[n]=round(u,6)
 return out
def main():
 totals={}
 for q in sorted(p.glob('*.step')):
  parts=c.importers.importStep(str(q)).val().Solids()
  assert all(o.isValid()for o in parts)
  totals[q.name]=len(parts)
 print('STEP views, not installed counts',totals,sum(totals.values()))
 assert len(totals)==7 and sum(totals.values())==150
 plates=rows('plates.csv')
 with zipfile.ZipFile(p/'oriented.zip')as z:
  for r in plates:
   b=z.read(r['id']+'.stl')
   assert hashlib.sha256(b).hexdigest()==r['mesh_sha256']
   assert (len(b)-84)//50==int(r['triangles'])
 print('inherited mesh counts / g / seconds',len(plates),sum(float(r['total_g'])for r in plates),sum(int(r['seconds'])for r in plates))
 dock=cad('table26');host=cad('f-S47');new=cad('stationary26')
 assert host.keys()==new.keys() and len(host)==2162 and len(dock)==698
 names=(p/'sleeves.txt').read_text().splitlines()
 changed=[k for k,s in host.items()if abs(s.Volume()-new[k].Volume())>.0001]
 assert set(changed)==set(names)
 print('volume changes',len(changed),'of',len(new),'table count',len(dock))
 dV=math.pi*(2.63**2-2.20**2)*.74
 dm=0
 for n in names:
  change=host[n].Volume()-new[n].Volume()
  assert abs(dV-change)<.0001 and abs(new[n].Volume()-dock[n].Volume())<.0001
  dm-=change*7.85/1000
 print('removed each mm3 / all g',dV,dm)
 signed=[t for t in rows('S48-delta.csv')if t['group']=='stationary']
 assert len(signed)==16 and abs(sum(float(t['delta_kg'])for t in signed)*1000-dm)<.00001
 masses={t['case']:float(t['kg'])for t in rows('mass.csv')}
 assert abs(masses['head_L25']+dm/1000-masses['head_sleeve_only'])<1e-9
 print('head, narrow, wide',*(masses[k]for k in ('head_sleeve_only','630_sleeve_only','714_sleeve_only')))
 tiparea=math.pi*(3.61**2-2.63**2)
 print('max-head annular area mm2 and MPa per kN if uniform',tiparea,1000/tiparea)
 print('sleeve-to-shank ideal radial play / residual offset after 0.1 nominal, angular allowance over through-land only',
       .2,.1,math.degrees(math.atan(.1/(5.5749094-.74))))
 tested=0
 for i,(a,b) in enumerate([(76,111),(-76,111),(-76,-111),(76,-111)]):
  angle=math.degrees(math.atan2(b,a))
  for j,y in enumerate([-6,6]):
   k=f'L{i}_bushing{j}';s=new[k];sc=f'L{i}_M4x16_{j}'
   for dx in [0,.10,.20,.25,.28,.30]:
    t=turn(rod(145.6,146.1,2.35,y+dx),angle)
    body=turn(rod(140.5,146.1,2,y+dx),angle)
    vs,vt=vol(body,s),vol(t,s)
    assert (vs>1e-5)==(dx>.2) and (vt>1e-5)==(dx>.28)
    tested+=2
   # Gauge envelopes. Exact final wide parked host rather than an early build.
   w=turn(rod(146.1,178,3.8,y).fuse(rod(178,316,3.1,y),rod(316,388,12,y)),angle)
   sh=turn(rod(130.1,146.1,2,y).fuse(rod(145.6,146.1,2.35,y),rod(146.1,175.1,3.61,y)),angle)
   sweep=turn(rod(math.hypot(76,111)+6,145.1,3.2,y).fuse(rod(145.1,172,4.6,y)),angle)
   print(k,'tool, screw, removed-sleeve path',section(w,new,[sc]),section(sh,new,[sc]),section(sweep,new,[sc,k]))
   if i==j==0:
    for rad in [4.8,5,5.5,6]:
     q=turn(rod(145.1,172,rad,y),angle)
     print('external tool envelope radius',rad,section(q,new,[sc,k]))
 print('fillet and shank checks',tested)
 reject=cad('reject26');assert len(reject)==2178
 for side in [0,180]:
  def plug(length,pad=0):return turn(c.Solid.makeBox(16+2*pad,58+length,16.6+2*pad,(-8-pad,66,1015.7-pad)),side)
  for pad in [0,1,2]:
   print('side / extra per wall / 40 mm / 60 mm',side,pad,section(plug(40,pad),reject),section(plug(60,pad),reject))
  n='R5_panel_'+('2' if side==0 else '6')
  lo,hi=40,60
  for _ in range(15):
   mid=(lo+hi)/2
   if vol(plug(mid),reject[n])>1e-5:hi=mid
   else:lo=mid
  print('first plug hit travel, nominal gauge mm',n,lo,hi)
if __name__=='__main__':main()
