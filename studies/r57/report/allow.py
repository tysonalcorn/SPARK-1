"""R57 signed counts, sources and shared power budgets. Run from report."""
from pathlib import Path
from decimal import Decimal
from collections import Counter
import csv,sys
def rows(root,name):
 with (root/(name+'.csv')).open()as f:return list(csv.DictReader(f))
def check(a,b):assert abs(float(a)-float(b))<2e-5,(a,b)
def value(r,*keys):return (float(r[k]) for k in keys)
def emit(*v):print(*(round(x,6) if type(x)==float else x for x in v))
s=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../S52/studies/s52')
g=Path(sys.argv[2]) if len(sys.argv)>2 else Path('../G54/studies/g54')
l=Path('../L32')
e=Path('../EE54/hardware/electrical/ee54/tables')
# Compare the later system occurrence mapping to the earlier electrical scope.
raw=rows(e,'bom')
lots=rows(s,'out/lots')
part={r['id']:r for r in lots}
assert len(part)==len(lots)
ids=rows(s,'out/occurrences')
names={r['id']:r['lot'] for r in ids}
assert len(names)==len(ids)==len({(r['STEP_stem'],r['ordinal']) for r in ids})
mapped=[]
for k,j in part.items():
 occ=j['occurrences'].split()
 assert len(occ)==int(j['mapped'])
 mapped+=occ
 for obj in occ:assert names[obj]==k,(obj,k,names[obj])
assert len(set(mapped))==len(mapped)
emit('S52 lots, occurrence universe, named by exact lot, indirect only',len(lots),len(ids),len(mapped),len(ids)-len(mapped))
for r in raw:
 if r['status']=='option':continue
 j=part['E-'+r['key']]
 assert (j['unit_USD'],j['line_USD'])==(r['unit_USD'],r['extended_USD'])
 qty=int(j['qty'].split()[0])
 if r['key'] in ('WH','WDRV'):
  assert qty==4 and int(r['qty'])==2
  emit('supersession',r['key'],r['qty'],qty,int(j['mapped']))
 else:check(qty,r['qty'])
emit('EE54 status TBD',dict(Counter(r['status']for r in raw if r['extended_USD']=='TBD')))
for kind in sorted({r['scope']for r in lots}):
 group=[r for r in lots if r['scope']==kind]
 priced=[r for r in group if r['line_USD']not in ('TBD','','-','excluded')]
 emit(kind,len(group),'priced count and partial USD',len(priced),sum(Decimal(r['line_USD']) for r in priced))
h=rows(l,'BOM32')
assert not [r for r in h if r['USD_extended']!='TBD' and 'alternative' not in r['action']]
emit('BOM32 group counts',dict(Counter(r['action']for r in h)))
for r in rows(l,'bearing32'):
 p=float(r['Fr'])+2000*float(r['moment'])/54.7+.44*float(r['Fa'])
 check(18300/p,r['static'])
emit('minimum reserve static bearing ratio',min(float(r['static'])for r in rows(l,'bearing32')if r['scenario']=='reserved'))
# Differentiate a point check at open-circuit Voc and 86.25 mOhm from sustained duty or measured energy.
for r in rows(l,'energy32'):
 v,z,a,y,coil=value(r,'voc','R','arm','yaw','brake')
 amps=(a+y+2)/38.075
 pack=255.08412884953574+2.1+max(coil/.8,coil+5)+39.2*amps+max(2.4,39.2*amps*128/700)
 check(amps,r['MPQ_A']);check(pack,r['packW'])
 i,rail=value(r,'packI','packV')
 check(i*rail,pack);check(v-z*i,rail)
 if r['point']=='plus10' and r['mode']=='L32' and a==240 and y>=42:
  emit('active arm yaw W, card A, pack A, V, headroom for 40 V mOhm',y,amps,i,rail,((v-40)*40/pack-z)*1000)
# Additional coil on-time budget independent of G54 calculation.
coils=sum(float(r['Wh']) for r in rows(e,'parts_energy')if r['option']=='L31' and r['mode']=='stress' and r['route']=='mixed3' and r['name']=='brake coils' and r['side']=='D')
for r in rows(g,'results/energy'):
 if r['variant']!='L31' or int(float(r['drives']))!=4 or float(r['h'])!=3:continue
 base,=[float(t['maxD'])for t in rows(e,'summary')if t['option']=='L31'and t['route']=='mixed3'and t['env']=='cold'and t['mode']=='stress']
 w,c=value(r,'each_extra_coil_W','additional_controller_W')
 check(base+(coils*w/20/.82+c*3)/(40*.85),r['D_Ah'])
 if c==0:emit('extra coil W each, enabled hours, max extra controller W summed',w,coils/40,((15.6-base)*40*.85-coils*w/20/.82)/3)
# Separate upper and body restraints. G54's triangular-load screen with gravity.
for r in rows(g,'results/catch_requirement'):
 if r['fault']!='both_arm' or float(r['lever'])!=44:continue
 h,leg,E,F=value(r,'stroke','lever','witness_E','witness_F')
 margin=21200-11660
 need=2*E*1000/(leg*margin/(1.5*118)-2*F)
 check(need,r['min_stroke'])
 predicted=11660+1.5*118/leg*2*(E*1000/h+F)
 emit('arm-pair loss witness travel and theoretical minimum, bolt N, margin N',h,need,predicted,21200-predicted)
 if h==12:check(predicted,r['bolt_N'])

print('EE54 lines without a price in carry/replace/new',sum(r['status']not in ('option','review') and r['extended_USD']=='TBD' for r in raw))
for tab,field in [('sequence','gate'),('Q_access','stage')]:
 rows0=rows(s,'out/'+tab)
 for stage in ('early','late','built','wall','yoke-first','yoke-late','pin-tool','pin-insert') if tab=='sequence' else ('_roll-0.5','_roll0.5','_roll0_'):
  group=[r for r in rows0 if (r[field].split(':')[0]==stage if tab=='sequence' else stage in r[field])]
  emit(stage,'hit rows and count',sum(int(r['hits'])>0 for r in group),len(group))
assert not set(('B49_M4_0_244.5','B49_M4_0_309')) & set(names)
for gap,travel in [(1.3,.5),(2.2,.1)]:
 a=[r for r in rows(l,'catchforce32')if r['case']=='reserved'and r['removed']!='-1'and float(r['gap'])==gap and float(r['stroke'])==travel]
 for r in a:check(float(r['steady'])*2*(1+gap/travel),r['peak_N'])
 emit('head catch gap, stroke, largest N',gap,travel,max(float(r['peak_N'])for r in a))
for bias in [0.,.05,.1]:
 # Hold the same worst energy witness, not a complete receiver redesign.
 force=(21200-11660*(1+bias))*44/(1.5*118)
 emit('preload increment fraction, min linear travel mm',bias,2000*E/(force-2*F))


cross=rows(g,'results/bom_review')
maintained=[r for r in cross if r['branch']=='S52-Q maintained']
for r in maintained:
 assert r['group']in part and r['installed']==part[r['group']]['qty']
 assert r['amount_USD']==part[r['group']]['unit_USD']
assert all(float(r['increment_order_qty'])==0 for r in cross)
emit('G54 matches S52 quantity and price fields, excluded total',len(maintained),len(cross))
