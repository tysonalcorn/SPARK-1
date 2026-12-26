"""R58. Compare alternative assemblies with the same accessory inventory, not release weights.
Run in report with path to the root of public R57, optionally followed by S53/studies/s53, G55/studies/g55 and L33."""
from pathlib import Path
from csv import DictReader
from decimal import Decimal
from math import fsum, isclose, ceil, hypot
import sys
p=Path(sys.argv[1])/'studies/r57'
s,g,l=map(Path,sys.argv[2:5] if len(sys.argv)>2 else ('../S53/studies/s53','../G55/studies/g55','../L33'))
s=s/'out';g=g/'results'
q=p/'S52/studies/s52/out'
e=Path('../EE55/hardware/electrical/ee55/tables')
old=p/'EE54/hardware/electrical/ee54/tables'
def rows(a,key):
 with (a/(key+'.csv')).open()as f:return list(DictReader(f))
def one(T,**kw):
 r,=[r for r in T if all(r[k]==str(v)for k,v in kw.items())]
 return r
def vec(r):return tuple(float(r['kg'])*v for v in [1,*map(float,[r[i]for i in 'xyz'])])
def total(X):return tuple(map(fsum,zip(*X,strict=True)))
def neg(X):return tuple(-x for x in X)
def cg(X):return X[0],*[v/X[0]for v in X[1:]]
def emit(*a):print(*(round(i,6) if isinstance(i,float) else i for i in a))
def eq(a,b):assert all(abs(x-y)<1e-5 for x,y in zip(a,b,strict=True)),(a,b)
def index(T,k):
 d={r[k]:r for r in T};assert len(d)==len(T)
 return d
b=one(rows(q,'Q_mass'),pose='park_test',per_drive=5.,extra=0)
basis=vec(b)
roll=rows(q,'roll')
support=[t for t in roll if t['change'] in ('retire_actual_kit','undo_prior_retirement')]
assert len(support)==52 and sum(t['change']=='retire_actual_kit' for t in support)==36
credit=fsum(float(t['kg']) for t in support)
eq([credit,float(b['P_kg'])+fsum(float(t['kg']) for t in roll)],[-.392548824,basis[0]])
emit('Current loaded P, already included support, electronics, controller bays, Q kg',float(b['P_kg']),credit,fsum(float(t['kg']) for t in roll if t['change'].startswith('EE54')),fsum(float(t['kg']) for t in roll if t['change']=='two additional bays'),basis[0])
assert {t['id']for t in roll if t['id'].startswith('B49_M4')}=={'B49_M4_0_244.5','B49_M4_0_309'}

h=vec(one(rows(p/'L31','mass31'),id='head L31'))
h32=vec(one(rows(p/'L32','heads32'),basis='L32 plus external Node trial'))
d=rows(e,'delta')
eq(total([h,vec(d[0]),vec(d[1])]),h32)
el=total(vec(j) for j in d[2:])
base=total([basis,neg(h),el])
rotary=(.28,0.,0.,.28*821)
heads={'L32':h32,**{k:vec(one(rows(l,'assembly33'),candidate=k,case='incl_external')) for k in ['F','D2']}}
heads["D2"]=total([heads["D2"],rotary])
placed=total([base,h32])
case=dict(pose='park_test',unit=5.,extra=0,pack='B30')
eq(vec(one(rows(e,'mass'),case='placed',**case)),placed)
ext=total([vec(one(rows(e,'mass'),case='challenge',**case)),neg(placed)])
assert abs(ext[0]-2.129)<1e-6
emit('S52Q, EE electronics alone, L31 out, L32 plus Node in, net EE55 with drives/test load',basis[0],el[0],-h[0],h32[0],placed[0])
D2=one(rows(l,'rotary_budget'),source='EE55',pose='park_test',per_drive=5.,extra=0)
m0,_,_,z0=cg(total([base,heads['D2']]))
eq([m0,z0],[float(D2['with_rotary']),float(D2['z'])])
emit('L33 D2 with ring, EE55 Q gross before skin and Z mm',heads['D2'][0],m0,z0)
emit('Separate open allowance sensitivity kg and kg*mm',*ext)
dlt=rows(s,'mass_delta')
def bundle(label):
 return total(tuple(float(r[k])for k in ['kg','MX','MY','MZ'])for r in dlt if r['group']in label.split())
skin=bundle('lid_old lid_new');beam=bundle('wheel retired')
eq(total([placed,skin,beam]),vec(one(rows(s,'mass'),pose='park_test',unit=5.,extra=0,case='placed')))
K=rows(g,'mass_change');R=rows(g,'rocker_mass')
p1=vec(one(K,id='K55_plate'));p2=vec(one(R,id='K55_plate'))
eq(p1,neg(p2))
overlap=set(i['id'] for i in dlt if i['group']=='retired')&set(i['id']for i in R if float(i['kg'])<0)
emit('overlapping retirements between two rocker options',len(overlap),*sorted(overlap))
assert len(overlap)==12
def sums(T):return total(vec(i)for i in T)
receiver=sums(K);transverse=sums(R)
emit('delta kg U skin, S53 beam, K55 receiver, G55 rocker, direct K55 plate undone and replaced',skin[0],beam[0],receiver[0],transverse[0],p1[0],float(one(R,id='K55_deck')['kg']))
charged=[r for r in rows(old,'delta_mass')if r['start']=='S51' and r['item'].startswith('B49_M4')]
assert len(charged)==2
assert {i['item']for i in charged}=={'B49_M4_0_244.5','B49_M4_0_309'}
assert not any(i['id'] in {j['item']for j in charged} for i in rows(s,'delta'))
emit('already charged B49 lid g',sums(charged)[0]*1e3)
# Current SKF listing 0.0721 kg vs study 0.068 each. Archived data sheet 0.071 kg.
brg=[r for r in dlt if r['id'].startswith('B53_6004')]
assert len(brg)==2
adjust=tuple(c*(.0721/.068-1)for c in (total(tuple(float(r[k])for k in ['kg','MX','MY','MZ'])for r in brg)))
emit('S53 SKF catalog mass correction g',adjust[0]*1000)
sides={'rigid':(0,0,0,0),'S53+SKF':total([beam,adjust]),'G55+K55':total([receiver,transverse])}
emit('Same B30, four 5 kg drives, 500 g load, U53 skin, EE55 electronics incl reserved yaw bay. Nominal kg and CG mm, plus challenge kg, available drive kg each under 110 kg comparison before/after challenge')
for n,v in sides.items():
 for m,t in heads.items():
  X=total([base,v,t,skin]);grow=X[0]+ext[0]-(rotary[0]if m=='D2'else 0)
  emit(n,m,*cg(X),grow,5+(110-X[0])/4,5+(110-grow)/4)
oldlot={i['key']:i for i in rows(old,'bom')if i['status']!='option'and i['extended_USD']!='TBD'}
basecost=sum(Decimal(t['extended_USD'])for t in oldlot.values())
lots=index(rows(q,'lots'),'id')
now=index(rows(e,'BOM'),'id')
for i,j in [('WH-S','E-WH'),('WDRV','E-WDRV')]:
 assert int(now[i]['trial_qty'])==int(lots[j]['qty'].split()[0])==4
selected=[t for t in now.values() if t['category']in ('reference','branch','new bought','protection','made','head reference')]
priced=[t for t in selected if t['USD_group']!='TBD']
for t in priced:
 assert Decimal(t['USD_each'])*ceil(Decimal(t['trial_qty'])/Decimal(t['stock_pack']))==Decimal(t['USD_group'])
k={t['id']for t in priced}
assert k==set(oldlot)|{'Y'}
cost=sum(Decimal(t['USD_group'])for t in priced)
assert cost-basecost==Decimal('169.89')
assert int(now['FMNT']['trial_qty'])+int(now['CHOLDER']['trial_qty'])==4
emit('Electrical only. Prior, new partial USD, change, priced lines, unresolved incl bundled',basecost,cost,cost-basecost,len(priced),len(selected)-len(priced))
emit('USCC1 mounts 2 main + 2 local. TEP100 appears once. Charger included. Assume single-unit fuse pricing.')
sl=index(rows(s,'lots'),'id')
eq([sum(float(j['USD_group'])for j in sl.values()if j['USD_group']!='TBD')],[float(cost)+77.80])
for t in priced:
 m=sl['E-'+t['id']]
 assert m['USD_group']==t['USD_group']and m['quantity'].split()[0]==t['trial_qty']
assert 'E-AX' not in sl and 'AX' in now
assert all(int(sl[i]['mapped'])==n for i,n in [('E-WH',8),('E-WDRV',4),('H-Node',0),('B-6004',2),('W-motorbolt',20)])
a=rows(g,'part_delta')
grp=rows(g,'BOM')
inc=[r for r in grp if r['installed_delta']=='yes']
assert len(a)==len(index(a,'id'))==sum(int(u['n'])for u in inc)
assert set(i['id']for i in a)==set(i['id']for i in K+R)-{'K55_plate'}
eq([sum(float(r['delta_kg'])for r in a),sum(float(r['net_kg'])for r in inc)],2*[transverse[0]+receiver[0]])
attrs=rows(s.parent/'lid/rev','registration')
pairs=list(zip(attrs[::2],attrs[1::2],strict=True))
assert len(pairs)==108
def misses(m):
 return sum(any(float(t['max_keeper_offset'])<m or min(float(t[k]) for k in ['shaft','head','keeper','thread_preassembly'])<0 for t in duo)for duo in pairs)
for t in attrs:
 err=float(t['diameter_error_mm'])
 offset,slot=(4.75,0.) if t['station']=='240' else (4.8,.70)
 eq([offset-4.05-err/2-hypot(max(abs(float(t['dx']))-slot,0),float(t['dz']))],[float(t['max_keeper_offset'])])
emit('Keeper registration pairs at 0.25 and 0.55 mm offset, failures /108 and free offset limit mm',misses(.25),misses(.55),min(float(t['max_keeper_offset'])for t in attrs))
emit('S53 side USD incl two bearings, separate GBP for two keepers, G55 alternative signed positions and kg',cost+Decimal('77.80'),sum(Decimal(t['GBP_group'])for t in sl.values()if t['GBP_group']!='TBD'),len(a),sum(float(t['net_kg'])for t in inc))
f=one(rows(s,'bench_mass'),head='F',case='placed')
d2=one(rows(s,'bench_mass'),head='D2',case='placed')
eq([float(f['kg']),float(d2['kg'])+rotary[0]],[total([base,beam,skin,heads[i]])[0]for i in ['F','D2']])
emit('S53 comparative F, D2 before / after rotary, before SKF kg',float(f['kg']),float(d2['kg']),float(d2['kg'])+.28)
print('No physical or procurement release.')



