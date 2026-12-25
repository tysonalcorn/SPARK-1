"""L13 replacement boundary, USD partial estimates. No physical or procurement release.
Run python3 -B split.py --h48 PATH_TO_H48 to verify. Add --write to generate CSVs here.
"""
import argparse
import csv
import io
import math
from pathlib import Path
from collections import Counter

here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--h48',type=Path,default=here.parents[1])
parser.add_argument('--write',action='store_true')
args=parser.parse_args()
if not __debug__:
    raise RuntimeError('Run with assertions enabled')

def read(file):
    with (args.h48/file).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))

def emit(name,keys,rows):
    f=io.StringIO(newline='')
    w=csv.writer(f,lineterminator='\n')
    w.writerow(keys.split())
    for row in rows:
        assert len(row)==len(keys.split()),row
        w.writerow([round(x,6) if type(x)==float else x for x in row])
    out=here/(name+'.csv')
    if args.write:
        out.write_bytes(f.getvalue().encode())
    assert out.read_bytes()==f.getvalue().encode(),name

def close(a,b):
    assert abs(a-b)<.002,(a,b)

def usd(x):
    return float(x)

# L12 model chronology. Preserve the P-frame shell, electronics, eye, mast, grommet,
# crown itself and its 16 new underside cap screws. Pitch hardware is also in P.
cad={}
for r in read('l8/native/members.csv'):
    k=r['id']
    upper=r['frame']=='P' and (k=='L_crown_plate' or not k.startswith(('B2_','DV_','L_')))
    cad[k]=[upper,float(r['gram']),r['bounds_mm']]
for f in ['l9/cad/register.csv','l10/neck/register.csv','l12/results/stays.csv']:
    for r in read(f):
        for k in r.get('drop',r.get('replaces','')).split('|'):
            cad.pop(k,None)
        cad[r['id']]=[r.get('group')=='cap',float(r['g']),r.get('bounds',r.get('bounds_mm'))]
assert len(cad)==823
upper={k for k,v in cad.items() if v[0]}
pitch=('L_6800','B2_fork','B2_keeper','B2_lug','B2_lock_-1','B2_stop','B2_shim',
       'B2_shaft','L_fork','L_lug','L_stub','DV_slide','DV_pitch','D3_')
clamps=('J2_','J3_')
out=('J2_base','J2_keeper','J2_socket','J3_lower','J3_upper')
def boundary(k):
    if k in upper: return 'upper'
    if k.startswith(pitch): return 'pitch'
    if k.startswith(clamps) and not k.startswith(out): return 'rotary'
    if k=='L_rotor': return 'rotor_proxy'
    return 'replace'
for k in cad:
    cad[k][0]=boundary(k)!='replace'
mass=[]
for keep in ['upper','pitch','rotary','rotor_proxy','replace']:
    items=[r for k,r in cad.items() if boundary(k)==keep]
    mass.append([keep,len(items),sum(r[1] for r in items),min(float(r[2].split()[2]) for r in items),max(float(r[2].split()[5]) for r in items)])
close(mass[0][2],2081.169407)
close(sum(row[2] for row in mass),5282.209618)
emit('mass','scope count proxy_g min_z_mm max_z_mm',mass)
emit('parts','id boundary proxy_g bounds_mm',[[k,boundary(k),g,b] for k,(a,g,b) in sorted(cad.items())])

plan={x['basis']:x for x in read('l12/cost/parked.csv') if x['case']=='shared vise' and float(x['bar_credit_usd'])==0}
audit={x['batch']:x for x in read('l12/cost/audit.csv')}
codes={x['code']:x for x in read('l12/cost/code.csv')}
index={x['line_id'].removeprefix('S30-'):x for x in read('l10/order-index.csv')}
def B(numbers):
    return {'B%03d'%n for n in numbers}

dead=B([105,106,109,171,172,175,225])|{'N01'}
retired_process=B([107,*range(128,145),147,150,153,155,169,170])
retired_buys=B([36,39,40,41,42,173,*range(185,191),227])|{'N02','N04'}
assert not dead&(retired_process|retired_buys)
lines=[]
def line(treatment,bucket,key,what,a,b=None,note=''):
    assert treatment in ('retained','released','conditional','open')
    lines.append([treatment,bucket,key,what,a,a if b is None else b,note])

for code,x in codes.items():
    if code in dead:
        continue
    release=code in retired_process
    if not x['delete_usd']:
        continue
    note='B169 legacy G2 print allowance only. N9 additions not priced.' if code=='B169' else 'New rotor carries the old process allowance. Recheck with new blank and CAM.' if code=='B126' else ''
    line('released' if release else 'retained','process '+x['batch'],code,x['item'],
         usd(x['delete_usd']),usd(x['external_rate_usd']),note)
    for k in x['cad_ids'].split('|'):
        if k in cad:
            assert cad[k][0]!=release,(k,code)
for group,x in audit.items():
    if group in ('buys','F3'):
        continue
    if int(x['codes'])==0:
        line('retained','carry',group,'Original allocation',usd(x['grouped_usd']),
             note='No credit for shared, unpriced or mixed upper/lower tasks.')
        continue
    # All setup families survive because pitch retains the dog, strap and shafts.
    base=sum(float(y['delete_usd']) for y in codes.values() if y['batch']==group and y['delete_usd'])
    market=sum(float(y['external_rate_usd']) for y in codes.values() if y['batch']==group and y['external_rate_usd'])
    raw=usd(x['original_raw_usd'])
    fixed=usd(x['grouped_usd'])-base-raw
    close(fixed,usd(x['fixed_process_usd']))
    line('retained','family setup',group,
         'Shop preparation',fixed,usd(x['published_rate_case_usd'])-market-raw,
         'Retained across upper, pitch or rotary rebuild.')
line('retained','buys','audio','Fixed audio purchases',60.99,note='Remaining audio costs in carry.')
# Recalculate every active pack after the L12 deletion, then after the lower redesign.
for offer in read('l10/head-offers.csv'):
    keys=[k.removeprefix('S30-') for k in offer['line_ids'].split('|')]
    if not set(keys)-dead:
        continue
    active=[k for k in keys if k not in dead]
    for key in active:
        for id in index[key]['cad_ids'].split('|'):
            if id in cad: assert cad[id][0]==(key not in retired_buys),(id,key)
    note='|'.join(sorted({index[i]['comparison'] for i in active}))
    if offer['order_usd']=='TBD':
        line('open','buys','|'.join(active),offer['mpn'],'TBD',note='No USD offer credited')
        continue
    def packs(ids):
        n=sum(float(index[i]['quantity']) for i in ids)
        return math.ceil(n/float(offer['pack_qty']))*usd(offer['pack_price_usd'])
    close(packs(keys),usd(offer['order_usd']))
    keep=[k for k in active if k not in retired_buys]
    if keep:
        line('retained','buys','|'.join(keep),offer['mpn'],packs(keep),note=note)
    if len(keep)!=len(active):
        line('released','buys','|'.join(k for k in active if k not in keep),offer['mpn'],
             packs(active)-packs(keep),note=note)
line('retained','buys','H12_M3','Sixteen extra 6380 for crown',.96)
line('released','buys','H12_top+foot','Eight unknown screws',8.48,note='Prior allowance only.')
line('released','buys','H12_bar','Stay bar material',9.12)
line('released','process stays','H12_bar','Four stays',usd(plan['internal']['new_process_usd']),usd(plan['external']['new_process_usd']))
for r in read('l10/costmake/batches.csv'):
    if r['batch'] in ('K10','K05'):
        line('released','rail',r['batch'],r['stock_basis'],usd(r['partial_USD']),note='Carried proxy. Replace lower restraint and proof.')
for key in ['E-H-PROT','E-H-TAIL','E-Y2']:
    line('open','unallocated',key,index[key]['item'],'TBD',note='Reprice in new system')
line('open','new mount','H13','Stator retention, frame, adapter, stops, guard, wire management, proof','TBD',note='Retained B126 is the old rotor process allowance only.')

# Compare whole-lot changes independently. Require the replacement mount to be
# costed gross if taking the lot reductions. All other scopes keep stock at L12.
x=y=h=length=rod=turn=0
rod_lengths=[]
for q in read('l10/costmake/blanks.csv'):
    if q['id'] not in cad or not cad[q['id']][0]:
        continue
    w,l=float(q['reserve_x']),float(q['reserve_y'])
    if q['batch']=='plate':
        if x+w>304.8:
            y+=h
            x=h=0
        x+=w
        h=max(h,l)
    elif q['batch']=='bar':
        length+=l
    elif q['batch']=='pins':
        rod+=l
        rod_lengths.append(l)
    elif q['batch']=='lathe':
        turn+=l
    else:
        raise AssertionError(q['id'])
close(y+h,680.8)
close(length,148.1502)
close(rod,458.98)
fits=[0,0]
for l in sorted(rod_lengths,reverse=True):
    fits[fits.index(min(fits))]+=l
assert max(fits)+6<304.8
close(turn,76.5)
assert y+h+6<914.4 and 152.4<length+6<304.8 and rod+6<609.6 and turn+6<304.8
lots={r['lot']:r for r in read('l11/home/stock.csv')}
navy=float(lots['shop navy']['reserved'])
g169=next(r for r in read('l10/costmake/mapping.csv') if r['line_id']=='S30-B169')
navy-=float(g169['proxy_g'])*1.25/.85
assert 0<navy<1000
stock_rows=[]
for k,ref,need,minimum,assumption in [
    ('plate','NOX-plate-1',y+h,283.68,'Plate 12 by 36 inches replacing 12 by 48 in. Shelf length in mm.'),
    ('bar','NOX-bar-1',length,95.01,'Square 4 in by 12 in replacing 24 in. Demanded length in mm.'),
    ('pins','pins-1',rod,36.86,'Two 12 in rods. Recheck rod layouts, grades and bar feeds.'),
    ('lathe','lathe-1',turn,89.97,'Keep the large turning lot for pitch dog and stubs.'),
    ('PETG','shop navy',navy,94.95,'Remaining navy g under 1 kg. Other shop spools held. No new guard charged here.'),
    ('form',None,0,0,'Sheet stock unpriced upstream. No credit.')]:
    gross=usd(audit[k]['original_raw_usd'])
    line('retained','minimum lots',k,assumption,minimum)
    line('conditional','excess lots',k,assumption,gross-minimum)
    stock_rows.append([k,need,gross,minimum,gross-minimum,assumption,lots[ref]['reference'] if ref else 'TBD'])
assert 283.68+95.01>180
emit('stock','family retained_mm_or_g old_usd minimum_usd conditional_usd check reference',stock_rows)
emit('split','treatment account code description internal_usd external_usd note',lines)
summary=[]
net=[]
targets=[]
for mode,column in [('internal',4),('external',5)]:
    def amount(t):
        return sum(x[column] for x in lines if x[0]==t)
    fixed,possible,removed=map(amount,['retained','conditional','released'])
    old=usd(plan[mode]['new_parked_proxy_usd'])
    close(old,fixed+possible+removed)
    for repack in [False,True]:
        held=fixed if repack else fixed+possible
        limit=old-held
        scenario='repack' if repack else 'hold'
        summary.append([mode,scenario,old,held,limit,limit-.20*old,limit-.25*old,limit-.30*old])
        for option in [750,1000,1250,1500,1750,2000,2500]:
            targets.append([mode,scenario,option,held+option,old-held-option,100*(1-(held+option)/old)])
        print(mode,scenario,'old / carry / replace / limit for 25 pct',
              *(round(x,2) for x in (old,held,limit,limit-old/4)))
emit('summary','rates stock baseline_usd retained_usd break_even_usd target20_usd target25_usd target30_usd',summary)
emit('targets','rates stock replacement_budget_usd scenario_partial_usd saving_usd saving_pct',targets)

# Separately priced new drive. A motor with integrated electronics needs no second driver.
# Listing information reviewed 2026-12-25. Base pricing before freight, duty and tax.
gear='https://www.omc-stepperonline.com/85mm-hollow-rotary-actuator-platform-gear-ratio-10-1-backlash-3arc-min-for-nema-23-stepper-motor-hrp85kh-g10-d8'
motor='https://www.omc-stepperonline.com/icl-series-nema-23-integrated-closed-loop-stepper-motor-1-3nm-184-1oz-in-20-50vdc-w-14-bit-encoder-icl57-13'
scale='https://www.osmtec.com/gearboxes/hollow-rotary-actuator-platforms/85mm-hollow-rotary-actuator-platform-gear-ratio-10-1-backlash-3arc-min-for-nema-23-stepper-motor-hrp85kh-g10-d8'
offers=[
    ['HRP85KH-G10-D8',1,135.59,1340,gear,scale,'10:1, 33 mm through section, 74.2 mm platform height. Confirm net mass and overturning limit.'],
    ['iCL57-13',1,73.97,770,motor,motor,'8 x 21 mm shaft. Confirm flange alignment and engagement. 20 to 50 VDC service and isolated logic required.']]
emit('drive','model qty list_usd reference_g price_source mass_source check',offers)
pair=sum(x[1]*x[2] for x in offers)
pair_mass=sum(x[1]*x[3] for x in offers)
print('Drive USD',pair,'mass left before L12 parity g',round(mass[-1][2]-pair_mass,3))
# No credit for a reduced stock order in the reference cases. Old-code analogs
# are process sensitivities, not supplier pricing of new geometry.
def process(mode,c):
    return float(codes[c]['delete_usd' if mode=='internal' else 'external_rate_usd'])
for mode,s,old,carry,removed,*limits in summary:
    machine=process(mode,'B107')
    clamp=process(mode,'B150')
    guard=process(mode,'B169')
    before=carry+pair
    # Do not quietly carry a rail estimate if the new frame replaces it.
    net.append([mode,s,carry,pair,before,old-before,old*.8-before,old*.75-before,
                old*.7-before,machine,clamp,guard,before+machine+clamp+guard,
                old*.75-(before+machine+clamp+guard)])
emit('net','basis stock retained_usd new_pair_usd subtotal_before_new_mount_usd room_break_even_usd room20_usd room25_usd room30_usd base_process_proxy_usd clamp_process_proxy_usd guard_process_proxy_usd subtotal_with_three_proxies_usd room25_after_proxies_usd',net)
pools=[]
for t in ['retained','conditional','released']:
    for key in sorted({x[1] for x in lines if x[0]==t}):
        amounts=[sum(x[i] for x in lines if x[0]==t and x[1]==key) for i in (4,5)]
        pools.append([t,key,*amounts])
emit('pools','treatment scope internal_usd external_usd',pools)
print('Baseline arithmetic reconciles. Physical qualification, costs and supply remain open.')

# Alternative only. The core engineering selector may choose to leave the M26
# keeper and four soft catch sectors installed. Reinsert B147 processing once.
extra=[k for k in cad if k.startswith(('J2_keeper','J3_upper','J3_lower'))]
assert len(extra)==5
extra_mass=sum(cad[k][1] for k in extra)
variants=[]
for item in net:
    mode,s=item[:2]
    if s!='hold':
        continue
    for restore in [False,True]:
        adj=process(mode,'B147') if restore else 0
        grams=extra_mass if restore else 0
        variants.append([mode,'M26 and four soft catches retained' if restore else 'M26 and four soft catches retired',
                         adj,grams,item[2]+adj,item[4]+adj,item[6]-adj,item[7]-adj,mass[-1][2]-pair_mass-grams])
emit('interface','rates option add_usd add_g carry_usd pair_included_partial_usd remaining20_usd remaining25_usd mass_budget_g',variants)
notes=[
 ('L13 as drawn','Use scenario.csv and quote-gates.csv. New parts retain the M26 and four catches. Only one scenario applies. All totals exclude new fastener charges.'),
 ('Build sequence','Run split.py then scenarios.py with --h48 PATH_TO_H48. Use --write only to refresh CSVs. Earlier split rows are a cost bridge, not extra charges.'),
 ('New work','operation.csv shows the replacement processing. lots.csv and nest.csv price and locate stock. asdrawn.csv uses the 1000 g CAD motor allocation instead of the 770 g listing.'),
 ('Scope','One L12 parked reference with fixed audio. USD digital estimate reviewed 2026-12-25. All release holds remain.'),
 ('Reproduce','Run python3 -B split.py --h48 PATH_TO_H48. Only --write regenerates these CSV files.'),
 ('parts.csv','823 L12 records. Retain upper, pitch and rotary. Carry B126 old rotor as a proxy. Replace the rest. Verify interface.csv before design freeze.'),
 ('interface.csv','Select the retained M26 keeper and four catches for the L13 drawing. This adds B147 once. B153 and B155 stay within soft-material allowances. No lower or upper catches included twice.'),
 ('split.csv','Only the numeric rows sum into the selected L12 partial. Open prices excluded. Stock under conditional stays paid in hold cases. Preserve every family setup.'),
 ('stock.csv','Separate whole-lot sensitivity from L12 blank reservations. Final mounting stock and any changes to B126 must be re-nested. Never add the L12 stay savings a second time.'),
 ('summary.csv','Break-even and savings thresholds in USD for the entire replacement, including the drive pair. No fee changes. The K10 and K05 allowance is retired once.'),
 ('net.csv','Pair prices included once before remaining budgets. Optional process proxies use former B107 base, B150 socket and B169 PETG guard estimates, without stock costs. These are not prices for revised geometry.'),
 ('targets.csv','Illustrative costs of complete replacement, including the commercial pair and all new allowances. Compare within one rate basis.'),
 ('drive.csv','Reference listings omit shipping, tax and supplier-region surcharges. Verify 8 mm D shaft engagement and motor flange, axial and combined loading, net masses and lead space. Resolve vendor 8 Nm inertia-label ambiguity.'),
 ('Critical','Reprice new frame, independent restraint and arrest, guard, rotary stator clamp, mount and adapter machining, output sensing, protected power, harness and inspection. No motion permitted.'),
 ('Retained','Upper optics, privacy, array, controls and positive pitch checks remain. Keep B117 broaching, B127 stubs, B122 forming, B148 pilot posts, B154 saddle, B108 crown and moving cable checks. All conventional shop work remains paid.'),
 ('Unresolved','EM022-24GV, camera and LED services, N9 additions, protection, cable stock and assembly still incomplete. Pair motor feedback does not establish absolute head angle. No qualification, duty or cost compliance inferred.'),
 ('Evidence','l12/cost/parked.csv, audit.csv, code.csv, l10/head-offers.csv, l10/costmake/blanks.csv and l11/home/stock.csv. All paths relative to hardware/head/h48.')]
emit('readme','topic note',notes)
