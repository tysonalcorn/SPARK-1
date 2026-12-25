"""L13 as-drawn manufacturing sensitivities, USD 2026-12-25. No fastener adds.
Run python3 -B scenarios.py --h48 PATH_TO_H48 after split.py. Add --write to regenerate.
"""
from pathlib import Path
from collections import Counter
import argparse,csv,io,math

HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--h48',type=Path,default=HERE.parents[1])
p.add_argument('--write',action='store_true')
a=p.parse_args()
if not __debug__:
    raise RuntimeError('Assertions required')

def read(name):
    with ((HERE if '/' not in name else a.h48)/name).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))

def save(name,cols,rows):
    f=io.StringIO(newline='')
    w=csv.writer(f,lineterminator='\n')
    w.writerow(cols.split())
    for r in rows:
        assert len(r)==len(cols.split()),r
        w.writerow([round(x,5) if type(x)==float else x for x in r])
    path=HERE/name
    if a.write: path.write_bytes(f.getvalue().encode())
    assert path.read_bytes()==f.getvalue().encode(),name

def close(x,y):
    assert abs(x-y)<.002,(x,y)

old=read('l13/results/old.csv')
live={x['id'] for x in old if x['action']!='remove'}
ret={x['id'] for x in read('parts.csv') if x['boundary'] in ('upper','pitch','rotary')}
ret.update(x['id'] for x in old if x['id'].startswith(('J2_keeper','J3_upper','J3_lower')))
assert ret==live and 'L_rotor' not in live
new=read('l13/results/new.csv')
raw={r['id'][4:]:r for r in new if r['material'] in ('alu','PETG')}
def keys(prefix):
    return [k for k in raw if k.startswith(prefix)]
def extent(k):
    b=list(map(float,raw[k]['bounds'].split()))
    return tuple(round(b[j+3]-b[j],4) for j in range(3))

assert len(raw)==13
assert extent('pad')==(70,70,16.1)
assert all(extent(k)==(12,12,48.3) for k in keys('tube'))
close(float(raw['pad']['volume']),math.pi*(35**2-17**2-6*2.25**2)*16.1)
for k in keys('tube'):
    close(float(raw[k]['volume']),math.pi*(6**2-2.8**2)*48.3)
basis={r['rates']:r for r in read('interface.csv') if r['option'].endswith('retained')}
b126=next(x for x in read('l12/cost/code.csv') if x['code']=='B126')
l12={r['rates']:float(r['baseline_usd']) for r in read('summary.csv') if r['stock']=='hold'}
# Stock coordinates in mm. Small turning lengths use least-filled of two bars.
alloc=[]
x=y=shelf=bar=turned=0
pins=[0,0]
for r in read('l10/costmake/blanks.csv'):
    k=r['id']
    if k not in live and k!='L_rotor':continue
    source=r['batch']
    w,l=float(r['reserve_x']),float(r['reserve_y'])
    if source=='plate':
        if k=='L_rotor':
            k='U13_platform'
            w,l=sorted(extent('platform')[:2])
            w+=4
            l+=4
        if x+w>304.8:
            y+=shelf
            x=shelf=0
        alloc.append([source,k,x,y,w,l])
        x+=w
        shelf=max(shelf,l)
        assert x<=304.8
    elif source=='bar':
        alloc.append([source,k,0,bar,101.6,l])
        bar+=l
    elif source=='pins':
        i=pins.index(min(pins))
        alloc.append(['rod'+str(i+1),k,0,pins[i],15.875,l])
        pins[i]+=l
    elif source=='lathe':
        alloc.append([source,k,0,turned,50.8,l])
        turned+=l
    else: raise AssertionError(k)
# Allow six mm axial cut and end reserve per billet and each tube.
for k in keys('saddle')+['pad']:
    d,h,l=sorted(extent(k))
    assert max(h,l)+6<=101.6
    alloc.append(['bar','U13_'+k,0,bar,101.6,d+6])
    bar+=d+6
for i,k in enumerate(keys('tube')):
    alloc.append(['tube','U13_'+k,0,i*54.3,19.05,54.3])
assert extent('bridge')==(152,138,12.7)
alloc.append(['thick','U13_bridge',0,0,156,142])
assert y+shelf+6<=914.4 and max(turned,*pins,bar,4*54.3)+6<=304.8
for i,(lot,k,x1,y1,w1,h1) in enumerate(alloc):
    for lot2,k2,x2,y2,w2,h2 in alloc[:i]:
        if lot2==lot:
            assert min(x1+w1,x2+w2)<=max(x1,x2)+1e-6 or min(y1+h1,y2+h2)<=max(y1,y2)+1e-6
save('nest.csv','lot id x_mm y_mm width_mm length_mm',alloc)

stock={r['family']:r for r in read('stock.csv')}
navy=float(stock['PETG']['retained_mm_or_g'])
def guard_g(yield_ok):
    return sum(float(raw[k]['g']) for k in keys('skin'))*1.25/yield_ok
lots=[]
for k,used,limit in [('plate',y+shelf,914.4),('bar',bar,304.8),('pins',sum(pins),609.6),('lathe',turned,304.8),('PETG',navy+guard_g(.85),1000)]:
    r=stock[k]
    lots.append([k,used,limit,float(r['old_usd']),float(r['minimum_usd']),r['reference']])
assert navy+guard_g(.85)<1000 and navy+guard_g(.75)>1000
nox='https://noxmetals.com/products/'
lots.extend([['thick',156,203.2,0,48.07,nox+'6061-t651-plate-0-625x12x12-inch?compliance=dfars'],
             ['tube',217.2,304.8,0,3.03,nox+'6061-t6511-round-bar-0-75x12-inch']])
save('lots.csv','family used_mm_or_g available_mm_or_g carried_usd nested_usd source',lots)
delta=sum(q[4]-q[3] for q in lots)
close(delta,-177.9)
# Direct code estimates. Bridge and rotor need features and facing on two sides.
# Shared batch setup already retained. Metal minutes apply to the full listed group.
# blank mm3, CAM, fixture, cutting features, hand finishing and inspection, base attendance.
pw,pl=extent('platform')[:2]
stock_clamp=sum((h+6)*(l+7)*(d+6) for d,h,l in [sorted(extent(k)) for k in keys('saddle')])
routes={
 'platform':((pw+4)*(pl+4)*12.7,35,20,25,10,15,.7),
 'bridge':(156*142*15.875,45,25,42,15,15,.7),
 'saddle':(stock_clamp,25,15,24,14,10,.8),
 'pad':(76**2*22.1,20,20,22,7,8,.9),
 'tube':(math.pi*9.525**2*217.2,15,15,32,12,12,1)}
jobs=[]
totals=[]
for scenario,mode,repack,high in [('grouped_nested','internal',True,False),('external_held','external',False,False),('high_held','external',False,True)]:
    retained=basis[mode]
    oldcharge=float(b126['delete_usd' if mode=='internal' else 'external_rate_usd'])
    incoming=float(retained['pair_included_partial_usd'])
    start=incoming-oldcharge
    buy=delta if repack else 51.10
    bill=0
    for name,(blank,cam,setup,features,finish,check,attendance) in routes.items():
        ids=keys(name)
        net=sum(float(raw[k]['volume']) for k in ids)
        assert blank>net
        factor=1.5 if high else 1
        cam*=factor
        setup*=factor
        yield_ok=.8 if high else .9
        rough=(blank-net)/(7000 if high else 10000)
        run=(rough+features*factor)/yield_ok
        manual=(finish*factor+check*(2 if high else 1))/yield_ok
        machine=(setup+run)/60
        labor=(cam+setup+run*attendance+manual)/60
        fee=machine*(35 if name=='tube' else 45)+labor*38.1375
        if mode=='external':fee=cam/60*85+(machine+manual/60)*75
        bill+=fee
        jobs.append([scenario,name,len(ids),blank/1000,net/1000,cam,setup,yield_ok,rough,features*factor,run,manual,machine,labor,fee])
    accepted=.75 if high else .85
    hours=guard_g(accepted)/(14 if high else 18)
    hand=4*(12 if high else 8)/60+hours*(.08 if high else .04)
    guard=hours+hand*38.1375
    jobs.append([scenario,'skin',4,'',sum(float(raw[k]['volume']) for k in keys('skin'))/1000,
                 0,0,accepted,'','',hours*60,hand*60,hours,hand,guard])
    # Adverse planning reserve for special fixture rental, metrology or minimum billing.
    # Only the new process is exposed, never stock, inherited work, electronics or labor twice.
    contingency=(bill+guard)*.25 if high else 0
    full=start+buy+bill+guard+contingency
    totals.append([scenario,mode,l12[mode],incoming,-oldcharge,buy,bill,guard,contingency,full,l12[mode]-full,
                   .8*l12[mode]-full,.75*l12[mode]-full])
save('operation.csv','scenario group qty blank_cm3 net_cm3 program_min setup_min yield rough_first_min features_first_min run_with_retries_min hand_with_retries_min machine_h labor_h usd',jobs)
save('scenario.csv','scenario rate l12_usd pair_included_usd remove_B126_usd stock_change_usd new_metal_usd new_guard_usd special_process_reserve_usd before_new_fasteners_usd remaining_break_even_usd remaining20_usd remaining25_usd',totals)
for row in totals:print(row[0],*(round(x,2)for x in row[2:]))

# Reconcile price and CAD mass separately. The engineering gauge uses a higher
# mass for iCL57 than the product page. This calculation follows the drawing.
retained_g=sum(float(x['g']) for x in old if x['action']!='remove')
new_g=sum(float(x['g']) for x in new)
hardware=[x for x in new if x['material']=='steel']
assert len(hardware)==58
mass_rows=[['carried',len(ret),retained_g,'Prior rotor removed. M26 keeper and four soft catches retained.']]
for group in ('alu','PETG','steel','catalog','included'):
    r=[x for x in new if x['material']==group]
    mass_rows.append([group,len(r),sum(float(x['g']) for x in r),'New steel fasteners need separate pricing.' if group=='steel' else 'Design estimate'])
mass_rows.append(['assembled',len(ret)+len(new),retained_g+new_g,'Assigned CAD mass, excluding unassigned equipment.'])
save('asdrawn.csv','scope bodies g basis',mass_rows)
# Tooling and sourcing gates. All timing figures are by group for one robot.
gates=[
 ('Scope','One parked L13 comparison. USD references 2026-12-25. No release. Only scenario.csv contains full new processing. Choose one row.'),
 ('Calculation','Start with interface.csv retained M26 and four catches, pair included. Reverse old B126 once, then add stock change, all new metal work, guard and adverse reserve. New fasteners and incremental electrical, qualification, freight, taxes and assembly charges excluded.'),
 ('References','L12 grouped basis at l12/cost/process.py. New register l13/results/new.csv. L12 shared setups remain paid. No credits for yaw controls, pitch, active eye, guard engineering or PCB simplification.'),
 ('Nested case','First-lot before purchase. Replace L12 lot sizes only where nest.csv supports the cut. Net stock change is $51.10 added less $229.00 downsizing. Keeping original lots increases this case by $229.00.'),
 ('Held cases','Hold existing stock and add only $51.10. Joint NOX order assumes the $180 minimum met. Small independent cut orders need separate minimum and freight checks.'),
 ('Stock choices','Half-inch plate 12 x 36 in, 4 in square bar 12 in and two 12 in small steel rods. Keep one 12 in large turning lot. One shared navy PETG spool after nesting.'),
 ('Bridge','NOX 6061-T651 five-eighths inch plate 8 x 8 in $48.07. L12 half-inch nominal has no cleanup to 12.7 mm. Reserve 156 x 142 x 15.875. Verify rib bearing, pocket webs, thread engagement, setup tooling and flatness.'),
 ('Platform','Use shared 12.7 plate. Finished 4 mm web with new swept width. Recheck post-machining warp, recesses, head lands, bearing registration, fastening and dynamic clearance.'),
 ('Clamp','Two distinct split halves from 4 in square bar. Charge full cut lengths but saw-trim before roughing. Verify paired concentricity, liner compression, M26 keeper, strain relief and rotor rub.'),
 ('Pad','One 76 x 76 x 22.1 trim from shared bar. Final OD70 ID34 x 16.1, six diameter 4.5 holes at radius 31.25. Outer ligament only 1.50 mm nominal. Require bolt support, coaxiality and fatigue review.'),
 ('Park tubes','One NOX 6061-T6511 diameter 0.75 in solid rod 12 in $3.03. Four cuts at 54.3 mm include 6 mm total facing and kerf per part. Finish OD12 ID5.6 x 48.3. Inspect matched lengths, parallel faces, bearing, buckling and retention.'),
 ('Guard','Use net CAD grams times 1.25 / yield, 18 g/h, 8 min per piece plus 4 percent attendance. Count $1/h machine and $38.1375/h paid attendance. Fit, actual slice, support removal, creep, pinch and retention proof still open.'),
 ('Base process','CAM and setup once per group. Roughing from blank minus CAD volume at 10 cubic cm/min. Add feature minutes, divide repeat and finish time by 0.90. Internal labor $38.1375/h plus machine $45/h except tube $35/h. Run attendance 70,70,80,90,100 percent in operation.csv order.'),
 ('External','Replace new metal cost with Illinois Tech comparison $85/h offline programming plus $75/h machine occupancy and nonoverlapping manual finishing. No additional labor stack. Source https://www.iit.edu/machine-shop/about'),
 ('High case','Only new manufacturing changes from external held. 1.5 times program, setup, features and finishing, 2 times inspection, 7 cubic cm/min, 80 percent metal yield. Print at 14 g/h and 75 percent yield, 12 min per piece and 8 percent attendance. Additional 25 percent contingency only on new processing for special fixtures, metrology or minimum charges. Replace reserve with actual quote.'),
 ('Inspection','Nominal metrology minutes by group before yield. Platform 15, bridge 15, saddle pair 10, pad 8 and tubes 12. Machining rows do not include new fastener purchase or final installation.'),
 ('Controls','Keep all hold points. Verify unit mass, bus stability, driver and output feedback, slip ring length and current, cable drag, independent arrest and guarded service before any physical decision.'),
 ('Replay','Run python3 -B split.py then python3 -B scenarios.py using --h48 PATH_TO_H48 for both if necessary. Only --write regenerates the associated CSV files.')]
save('quote-gates.csv','item notes',gates)
