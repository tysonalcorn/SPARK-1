# SPDX-License-Identifier: MIT
"""S46 original SPARK integration. Read native CAD from this package only."""
from common import *
def pick(k):return load(Path('parts/'+k+'.zip').read_bytes())
def assemble():
 D=pick('carried')
 assert len(D)==2010
 inserts=pick('insert');N=pick('pods')|pick('return')|pick('jaw')
 assert len(inserts)==29 and len(N)==9
 old={k:D.pop(k) for k in ('S45_keel','trim_tray','G44_hi','G44_lo',*[f'J24_door{i}'for i in range(4)])}
 retired=old|{k:D[k] for k in N|inserts if k in D}
 D.update(inserts); D.update(N)
 assert len(D)==2035
 return D,N,retired
if __name__=='__main__':
 D,N,old=assemble()
 save(out/'S46-full.zip',D)
 rows=[]
 for sign,g in [(-1,old),(1,N)]:
  for k,v in g.items():
   if k not in ['S45_keel','trim_tray','G44_hi','G44_lo'] and k not in N:continue
   rows.append([('remove-'if sign<0 else 'add-')+k,round(sign*1.27e-6*v.Volume(),10),*v.Center().toTuple(),'solid PETG planning density 1.27 g/cm3'])
 wr('shell-mass','id kg x y z note',rows)
 print('delta',sum(q[1]for q in rows),'combined',len(D),flush=True)
 for name,g in [('upper',pick('insert')),('lower',N)]:
  bad=verify(D,g,'installed-'+name);print('interferences',bad[:20],flush=True)
 wr('change','id disposition',[[k,'retire or replace']for k in old]+[[k,'substitute']for k in pick('insert')|N])
