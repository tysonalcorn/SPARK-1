"""Read L22's installed geometry and replace one prior head in the S44 preview ledger."""
from pathlib import Path
import cadquery as cq, numpy as np, io,csv,zipfile,collections
cq.Shape._bool_op.__defaults__=(False,)
L=zipfile.ZipFile('inputs/SPARK-1-L22-review.zip')
def tab(n):return list(csv.DictReader(io.StringIO(L.read(n+'.csv').decode())))
def parts(n):
 z=zipfile.ZipFile(io.BytesIO(L.read(n+'.zip')))
 return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
def put(n,rows):
 with open(n+'.csv','w')as f:
  w=csv.DictWriter(f,rows[0].keys());w.writeheader();w.writerows(rows)
def mcheck(j):
 old={r['id']:float(r['g'])for r in tab('L21-mass')}; ids=tab('mass')
 cent={r['id']:r for r in tab('centres')};sumg=collections.Counter();f=collections.Counter()
 rows=[];tol=[];counts=collections.Counter()
 for r in ids:
  k=r['id'];g=float(r['grams']);s=r['scope'];m=r['material'];sumg[s]+=g;counts[s]+=1
  if s in ('bench','workholding'):continue
  xyz=np.array(j[k].Center().toTuple());v=j[k].Volume()
  if m=='L21':assert abs(g-old[k])<1e-6
  if m in ('steel','Al'):tol.append((abs(v*dict(steel=.00785,Al=.00270)[m]-g),k))
  assert max(abs(xyz-np.array([float(cent[k][i])for i in 'xyz'])))<.0001
  rows.append(dict(id=k,scope=s,g=g,x=xyz[0],y=xyz[1],z=xyz[2],kgm300=(xyz[2]-300)*g/1e6))
  f[m]+=g
 print('Reconciled rows',counts,sumg,'max metal error g',max(tol),'material totals',f)
 put('head-reconciliation',rows)
 assert set(cent)=={r['id']for r in rows} and len(rows)==710
 assert len(j)==1964
 print('rotary search',[k for k in j if 'rotary'in k.lower()])
 M=sum(f.values())/1000; mm=sum(r['kgm300']for r in rows)
 print('Head',M,'Z',300+1000*mm/M,'kgm about Z300',mm)
 M0=next(r for r in tab('s44-module')if r['group']=='L21'and r['scenario']=='mid')
 m=float(M0['kg']);mm0=m*(float(M0['z_mm'])-300)/1000
 print('kg less relative to L21',m-M,'max added grams for 3.5 kg cut vs 8.5052914kg',1000*(8.5052914-M-3.5))
 key=lambda r:tuple(r[k] for k in 'pack space scenario growth extended'.split())
 initial={key(r):r for r in tab('s44-pack')}
 out=[];errors=[]
 for rec in tab('s44-delta'):
  a=initial[key(rec)]; wt=float(rec['additional_kg'])
  kg=float(a['kg'])-m+M+wt
  mo=float(a['about300_kgm'])-mm0+mm+wt*.620
  Z=300+1000*mo/kg
  errors.append(max(abs(kg-float(rec['total_kg'])),abs(Z-float(rec['z_mm'])),abs(mo/.64-float(rec['further_cut940']))if mo>0 else 0))
  if rec['extended']=='1' and rec['space']=='raised_10mm' and rec['scenario']=='mid'and wt==.5:
   out.append(dict(pack=a['pack'],growth=a['growth'],gravity_z=round(Z,5),kg=round(kg,5),excess_kgm=round(mo,6),kg_at940_to_cut=round(max(0,mo/.64),5),max_growth_centroid_for_6111g_mm=round(300-1000*mo/6.111,3)if a['growth']=='0'else'',mass_margin_110kg=round(110-kg,4)))
 print('S44 preview delta',len(errors),'max error kg or mm',max(errors))
 assert max(errors)<.0001
 put('cg-crosscheck',out)
 rs=tab('s44-final'); assert len(rs)==65
 print('changed identifiers missing from joint',[r['id']for r in rs if r['id']not in j])
 for r in rs:
  if r['id']in j and abs(j[r['id']].Volume()-float(r['volume']))>.03:print('vol differs',r['id'],j[r['id']].Volume(),r['volume'])
 print('Unassigned',[(r['id'],r['g'])for r in rs if r['material']=='TBD'])
if __name__=='__main__':mcheck(parts('joint'))
